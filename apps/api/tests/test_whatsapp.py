import pytest
from sqlalchemy import text

from app import whatsapp as servico
from dominio import whatsapp as wa
from tests.test_api import cliente, token  # noqa: F401 (fixture)
from tests.test_api_carteira import api, auth  # noqa: F401


@pytest.mark.parametrize(
    ("entrada", "saida"),
    [
        ("(11) 91234-5678", "5511912345678"),
        ("+55 21 3456-7890", "552134567890"),
        ("11912345678", "5511912345678"),
    ],
)
def test_normaliza(entrada, saida):
    assert wa.normalizar(entrada) == saida


@pytest.mark.parametrize("numero", ["123", "+1 415 555 0100", "(01) 91234-5678", "5511912"])
def test_numero_invalido(numero):
    with pytest.raises(wa.NumeroInvalido):
        wa.normalizar(numero)


def test_mascara_e_codigo():
    assert wa.mascarar("5511912345678") == "+55 (11) •••••-5678"
    c = wa.novo_codigo()
    assert len(c) == 6 and c.isdigit()
    assert wa.hash_codigo("123456", "u1", "s") != wa.hash_codigo("123456", "u2", "s")


class Falso:
    def __init__(self):
        self.enviados = []

    def enviar(self, numero, texto):
        self.enviados.append((numero, texto))


@pytest.fixture
def falso(monkeypatch):
    f = Falso()
    monkeypatch.setattr(servico, "_enviador", lambda: f)
    monkeypatch.setattr(servico, "enviador_configurado", lambda _s: f)
    return f


def pedir(api, numero="11912345678", sub="u1"):  # noqa: F811
    return api.post("/v1/conta/whatsapp", json={"numero": numero}, headers=auth(sub))


def confirmar(api, codigo, sub="u1"):  # noqa: F811
    return api.post("/v1/conta/whatsapp/confirmar", json={"codigo": codigo}, headers=auth(sub))


@pytest.mark.db
def test_cadastro_confirmacao_e_remocao(api, db, falso):  # noqa: F811
    assert api.get("/v1/conta/whatsapp").status_code == 401
    vazio = api.get("/v1/conta/whatsapp", headers=auth()).json()
    assert vazio == {"disponivel": True, "numero": None, "confirmado": False}

    r = api.post("/v1/conta/whatsapp", json={"numero": "(11) 91234-5678"}, headers=auth())
    assert r.status_code == 200, r.text
    assert r.json() == {"disponivel": True, "numero": "+55 (11) •••••-5678", "confirmado": False}
    numero, mensagem = falso.enviados[0]
    assert numero == "5511912345678"
    codigo = mensagem.split("*")[1]

    # Pedir de novo em menos de um minuto é recusado.
    assert (
        api.post("/v1/conta/whatsapp", json={"numero": "11912345678"}, headers=auth()).status_code
        == 429
    )
    # Outro usuário não confirma com o código deste.
    assert (
        api.post(
            "/v1/conta/whatsapp/confirmar", json={"codigo": codigo}, headers=auth("u2")
        ).status_code
        == 409
    )
    errado = "000000" if codigo != "000000" else "111111"
    assert (
        api.post(
            "/v1/conta/whatsapp/confirmar", json={"codigo": errado}, headers=auth()
        ).status_code
        == 422
    )
    r = api.post("/v1/conta/whatsapp/confirmar", json={"codigo": codigo}, headers=auth())
    assert r.status_code == 200 and r.json()["confirmado"] is True

    exportado = api.get("/v1/conta/exportar", headers=auth()).json()
    assert exportado["whatsapp"][0]["numero"] == "5511912345678"

    assert api.delete("/v1/conta/whatsapp", headers=auth()).status_code == 204
    assert api.get("/v1/conta/whatsapp", headers=auth()).json()["numero"] is None


@pytest.mark.db
def test_tentativas_expiracao_e_limite(api, db, falso):  # noqa: F811
    api.post("/v1/conta/whatsapp", json={"numero": "11912345678"}, headers=auth())
    for _ in range(servico.TENTATIVAS):
        api.post("/v1/conta/whatsapp/confirmar", json={"codigo": "999999"}, headers=auth())
    codigo = falso.enviados[0][1].split("*")[1]
    assert (
        api.post(
            "/v1/conta/whatsapp/confirmar", json={"codigo": codigo}, headers=auth()
        ).status_code
        == 410
    )

    with db.begin() as conn:
        conn.execute(
            text(
                "UPDATE whatsapp_usuarios SET codigo_enviado = now() - interval '2 minutes', "
                "envios_hoje = :n"
            ),
            {"n": servico.ENVIOS_POR_DIA},
        )
    r = api.post("/v1/conta/whatsapp", json={"numero": "11912345678"}, headers=auth())
    assert r.status_code == 429 and "amanhã" in r.json()["detail"]
    assert api.post("/v1/conta/whatsapp", json={"numero": "123"}, headers=auth()).status_code == 422


@pytest.mark.db
def test_sem_evolution_responde_503(api, monkeypatch):  # noqa: F811
    monkeypatch.setattr(servico, "enviador_configurado", lambda _s: None)
    assert api.get("/v1/conta/whatsapp", headers=auth()).json()["disponivel"] is False
    r = api.post("/v1/conta/whatsapp", json={"numero": "11912345678"}, headers=auth())
    assert r.status_code == 503


def test_enviador_evolution(respx_mock):
    from app.notificacao import EnviadorEvolution

    rota = respx_mock.post("https://evo.exemplo/message/sendText/minha").respond(201, json={})
    EnviadorEvolution("https://evo.exemplo/", "chave", "minha").enviar("5511912345678", "oi")
    req = rota.calls.last.request
    assert req.headers["apikey"] == "chave"
    assert req.content == b'{"number":"5511912345678","text":"oi"}'
