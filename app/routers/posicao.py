from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.posicao import PosicaoResponse
from app.services import posicao as service

router = APIRouter(prefix="/fundos")


@router.get("/{fundo_id}/posicao", response_model=list[PosicaoResponse])
def consultar(fundo_id: int, data: date, db: Session = Depends(get_db)):
    try:
        return service.posicao_do_fundo(db, fundo_id, data)
    except service.FundoNaoEncontrado:
        raise HTTPException(status_code=404, detail="Fundo não encontrado")