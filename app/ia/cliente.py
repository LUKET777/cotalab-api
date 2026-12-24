import anthropic

from app.config import settings
from app.errors import ErroDeNegocio


class IaDesligada(ErroDeNegocio):
    status = 503
    mensagem = "Os recursos de IA estão desligados: falta configurar a chave da API"


def get_cliente_ia() -> anthropic.Anthropic:
    """A chave vive só no back-end. Os testes trocam esta dependência por um falso."""
    if not settings.anthropic_api_key:
        raise IaDesligada
    return anthropic.Anthropic(
        api_key=settings.anthropic_api_key, timeout=60, max_retries=1
    )
