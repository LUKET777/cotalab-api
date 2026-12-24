from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Usuario
from app.routers.deps import usuario_atual
from app.routers.documentacao import doc
from app.schemas.boleta import BoletaCreate, BoletaLote, BoletaResponse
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
        (401, 404, 409, 422),
        201,
    ),
)
def criar(
    dados: BoletaCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(usuario_atual),
):
    [boleta] = service.criar_boletas(db, [dados], usuario.id)
    return boleta


@router.post(
    "/lote",
    response_model=list[BoletaResponse],
    **doc(
        "Lançar várias boletas",
        "Usada depois de revisar uma nota de corretagem: grava todas ou nenhuma.",
        [BOLETA],
        (401, 404, 409, 422),
        201,
    ),
)
def criar_lote(
    dados: BoletaLote,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(usuario_atual),
):
    return service.criar_boletas(db, dados.boletas, usuario.id)
