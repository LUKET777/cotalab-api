from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.routers.documentacao import doc
from app.schemas.boleta import BoletaCreate, BoletaResponse
from app.services import boleta as service

router = APIRouter(prefix="/boletas", tags=["boletas"])

BOLETA = {
    "id": 1,
    "fundo_id": 1,
    "ativo_id": 1,
    "data": "2026-12-07",
    "tipo": "compra",
    "quantidade": "100",
    "preco": "20.00",
}


@router.post(
    "",
    response_model=BoletaResponse,
    **doc(
        "Lançar boleta",
        "Compra ou venda. Recalcula a cota a partir da data da boleta.",
        BOLETA,
        (404, 409, 422),
        201,
    ),
)
def criar(
    dados: BoletaCreate,
    db: Session = Depends(get_db),
):
    [boleta] = service.criar_boletas(db, [dados])
    return boleta
