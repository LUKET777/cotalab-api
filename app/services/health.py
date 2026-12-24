from app.repositories.health import banco_responde
from app.schemas.health import HealthResponse


def verificar_saude() -> HealthResponse:
    if banco_responde():
        return HealthResponse(status="disponivel", banco="funcionando")
    return HealthResponse(status="indisponivel", banco="fora do ar")
