"""Envio de mensagens pelo WhatsApp via Evolution API, atrás de uma interface simples.

Evolution API v2: POST {url}/message/sendText/{instancia}, cabeçalho `apikey`, corpo
{"number": "5511999999999", "text": "..."}.
"""

from typing import Protocol

import httpx

from app.config import Settings


class Enviador(Protocol):
    def enviar(self, numero: str, texto: str) -> None: ...


class EnviadorEvolution:
    def __init__(self, url: str, api_key: str, instancia: str, timeout: float = 20.0):
        self.endpoint = f"{url.rstrip('/')}/message/sendText/{instancia}"
        self.api_key, self.timeout = api_key, timeout

    def enviar(self, numero: str, texto: str) -> None:
        r = httpx.post(
            self.endpoint,
            headers={"apikey": self.api_key},
            json={"number": numero, "text": texto},
            timeout=self.timeout,
        )
        r.raise_for_status()


def enviador_configurado(settings: Settings) -> Enviador | None:
    if not (settings.evolution_url and settings.evolution_api_key and settings.evolution_instancia):
        return None
    return EnviadorEvolution(
        settings.evolution_url, settings.evolution_api_key, settings.evolution_instancia
    )
