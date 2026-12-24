from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories import cota_diaria as cota_repository
from app.schemas.carteira import CarteiraResponse
from app.schemas.cota import CotaResponse
from app.schemas.movimentacao import MovimentacaoCreate, MovimentacaoResponse
from app.schemas.posicao import PosicaoResponse
from app.services import fundo as fundo_service
from app.services import movimentacao as movimentacao_service
from app.services.carteira import carteira_do_fundo
from app.services.posicao import posicao_do_fundo

router = APIRouter(prefix="/fundos", tags=["fundos"])


@router.get(
    "/{fundo_id}/posicao",
    response_model=list[PosicaoResponse],
)
def posicao(
    fundo_id: int,
    data: date,
    db: Session = Depends(get_db),
):
    return posicao_do_fundo(db, fundo_id, data)


@router.get(
    "/{fundo_id}/carteira",
    response_model=CarteiraResponse,
)
def carteira(
    fundo_id: int,
    data: date | None = None,
    db: Session = Depends(get_db),
):
    return carteira_do_fundo(db, fundo_id, data or date.today())


@router.get(
    "/{fundo_id}/cotas",
    response_model=list[CotaResponse],
)
def cotas(
    fundo_id: int,
    inicio: date | None = None,
    db: Session = Depends(get_db),
):
    fundo_service.buscar(db, fundo_id)
    return cota_repository.listar(db, fundo_id, inicio)


@router.get(
    "/{fundo_id}/movimentacoes",
    response_model=list[MovimentacaoResponse],
)
def movimentacoes(
    fundo_id: int,
    db: Session = Depends(get_db),
):
    return movimentacao_service.listar(db, fundo_id)


@router.post(
    "/{fundo_id}/movimentacoes",
    response_model=MovimentacaoResponse,
    status_code=201,
)
def movimentar(
    fundo_id: int,
    dados: MovimentacaoCreate,
    db: Session = Depends(get_db),
):
    return movimentacao_service.criar(db, fundo_id, dados)
