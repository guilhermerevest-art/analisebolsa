"""Cadastro do WhatsApp do usuário, confirmado por um código enviado ao próprio número."""

from sqlalchemy import Connection, text

from app.config import get_settings
from app.erros import Problema
from app.notificacao import Enviador, enviador_configurado
from app.usuario import exigir_usuario_existente
from dominio import whatsapp as wa

VALIDADE_MIN = 10
INTERVALO_S = 60
ENVIOS_POR_DIA = 5
TENTATIVAS = 5


def _enviador() -> Enviador:
    e = enviador_configurado(get_settings())
    if e is None:
        raise Problema(503, "o envio pelo WhatsApp ainda não está configurado no site")
    return e


def status(conn: Connection, user_id: str) -> dict:
    linha = (
        conn.execute(
            text("SELECT numero, confirmado_em FROM whatsapp_usuarios WHERE user_id = :u"),
            {"u": user_id},
        )
        .mappings()
        .one_or_none()
    )
    return {
        "disponivel": enviador_configurado(get_settings()) is not None,
        "numero": wa.mascarar(linha["numero"]) if linha else None,
        "confirmado": bool(linha and linha["confirmado_em"]),
    }


def pedir_codigo(
    conn: Connection, user_id: str, numero: str, enviador: Enviador | None = None
) -> dict:
    exigir_usuario_existente(conn, user_id)
    try:
        normalizado = wa.normalizar(numero)
    except wa.NumeroInvalido as e:
        raise Problema(422, str(e)) from e
    atual = (
        conn.execute(
            text(
                """
                SELECT codigo_enviado > now() - make_interval(secs => :s) AS recente,
                       CASE WHEN codigo_enviado::date = current_date THEN envios_hoje ELSE 0 END
                         AS envios
                FROM whatsapp_usuarios WHERE user_id = :u
                """
            ),
            {"u": user_id, "s": INTERVALO_S},
        )
        .mappings()
        .one_or_none()
    )
    if atual and atual["recente"]:
        raise Problema(429, "aguarde um minuto para pedir outro código")
    envios = atual["envios"] if atual else 0
    if envios >= ENVIOS_POR_DIA:
        raise Problema(429, "limite de códigos do dia atingido; tente amanhã")

    codigo = wa.novo_codigo()
    (enviador or _enviador()).enviar(normalizado, wa.mensagem_codigo(codigo))
    conn.execute(
        text(
            """
            INSERT INTO whatsapp_usuarios
              (user_id, numero, codigo_hash, codigo_expira, tentativas, codigo_enviado, envios_hoje)
            VALUES (:u, :n, :h, now() + make_interval(mins => :v), 0, now(), :e)
            ON CONFLICT (user_id) DO UPDATE SET
              numero = EXCLUDED.numero, confirmado_em = NULL, codigo_hash = EXCLUDED.codigo_hash,
              codigo_expira = EXCLUDED.codigo_expira, tentativas = 0,
              codigo_enviado = EXCLUDED.codigo_enviado, envios_hoje = EXCLUDED.envios_hoje
            """
        ),
        {
            "u": user_id,
            "n": normalizado,
            "h": wa.hash_codigo(codigo, user_id, get_settings().internal_jwt_secret),
            "v": VALIDADE_MIN,
            "e": envios + 1,
        },
    )
    return status(conn, user_id)


def confirmar(conn: Connection, user_id: str, codigo: str) -> dict:
    linha = (
        conn.execute(
            text(
                "SELECT codigo_hash, codigo_expira > now() AS valido, tentativas "
                "FROM whatsapp_usuarios WHERE user_id = :u AND confirmado_em IS NULL"
            ),
            {"u": user_id},
        )
        .mappings()
        .one_or_none()
    )
    if linha is None or linha["codigo_hash"] is None:
        raise Problema(409, "peça um código primeiro")
    if not linha["valido"] or linha["tentativas"] >= TENTATIVAS:
        raise Problema(410, "código expirado; peça outro")
    esperado = wa.hash_codigo(codigo.strip(), user_id, get_settings().internal_jwt_secret)
    if esperado != linha["codigo_hash"]:
        conn.execute(
            text("UPDATE whatsapp_usuarios SET tentativas = tentativas + 1 WHERE user_id = :u"),
            {"u": user_id},
        )
        conn.commit()
        raise Problema(422, "código incorreto")
    conn.execute(
        text(
            "UPDATE whatsapp_usuarios SET confirmado_em = now(), codigo_hash = NULL, "
            "codigo_expira = NULL WHERE user_id = :u"
        ),
        {"u": user_id},
    )
    return status(conn, user_id)


def remover(conn: Connection, user_id: str) -> None:
    conn.execute(text("DELETE FROM whatsapp_usuarios WHERE user_id = :u"), {"u": user_id})
