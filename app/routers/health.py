from fastapi import APIRouter, Response

from app.schemas.health import HealthResponse
from app.services.health import verificar_saude

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health(response: Response):
    resultado = verificar_saude()
    if resultado.status != "disponivel":
        response.status_code = 503
    return resultado