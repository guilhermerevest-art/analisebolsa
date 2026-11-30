"""Número de WhatsApp (puro): normalização e código de confirmação."""

import hashlib
import hmac
import re
import secrets


class NumeroInvalido(ValueError):
    pass


def normalizar(numero: str) -> str:
    """Número brasileiro no formato da Evolution API: 55 + DDD + número, só dígitos.

    Aceita "(11) 91234-5678", "+55 11 91234-5678", "11912345678" e afins.
    """
    digitos = re.sub(r"\D", "", numero)
    if numero.strip().startswith("+") and not digitos.startswith("55"):
        raise NumeroInvalido("informe um celular brasileiro com DDD")
    if len(digitos) in (10, 11):
        digitos = "55" + digitos
    if not re.fullmatch(r"55[1-9][0-9][0-9]{8,9}", digitos):
        raise NumeroInvalido("informe um celular brasileiro com DDD")
    return digitos


def mascarar(numero: str) -> str:
    """5511912345678 -> +55 (11) •••••-5678"""
    return f"+55 ({numero[2:4]}) •••••-{numero[-4:]}"


def novo_codigo() -> str:
    return f"{secrets.randbelow(1_000_000):06d}"


def hash_codigo(codigo: str, user_id: str, segredo: str) -> str:
    return hmac.new(segredo.encode(), f"{user_id}:{codigo}".encode(), hashlib.sha256).hexdigest()


def mensagem_codigo(codigo: str) -> str:
    return (
        f"Seu código do analisebolsa é *{codigo}*. Ele vale por 10 minutos.\n\n"
        "Se você não pediu este código, ignore esta mensagem."
    )
