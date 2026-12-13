from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.ativo import AtivoCreate, AtivoResponse
from app.services import ativo as service

router = APIRouter(prefix="/ativos")


@router.post("", response_model=AtivoResponse, status_code=201)
def criar(dados: AtivoCreate, db: Session = Depends(get_db)):
    try:
        return service.criar_ativo(db, dados)
    except service.TickerDuplicado:
        raise HTTPException(
            status_code=409,
            detail=f"Já existe um ativo com o ticker {dados.ticker}",
        )