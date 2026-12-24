from fastapi import APIRouter, Response

from app.routers.documentacao import doc
from app.schemas.health import HealthResponse
from app.services.health import verificar_saude

router = APIRouter()


@router.get(
    "/health",
    response_model=HealthResponse,
    **doc(
        "Saúde da API",
        "Diz se a API está de pé e se fala com o banco.",
        {"status": "disponivel", "banco": "funcionando"},
        (503,),
    ),
)
def health(response: Response):
    resultado = verificar_saude()
    if resultado.status != "disponivel":
        response.status_code = 503
    return resultado
