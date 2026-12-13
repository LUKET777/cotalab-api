from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.boleta import BoletaCreate, BoletaResponse
from app.services import boleta as service

router = APIRouter(prefix="/boletas")


@router.post("", response_model=BoletaResponse, status_code=201)
def criar(dados: BoletaCreate, db: Session = Depends(get_db)):
    try:
        return service.criar_boleta(db, dados)
    except service.FundoNaoEncontrado:
        raise HTTPException(status_code=404, detail="Fundo não encontrado")
    except service.AtivoNaoEncontrado:
        raise HTTPException(status_code=404, detail="Ativo não encontrado")
    except service.PosicaoInsuficiente:
        raise HTTPException(status_code=409, detail="Posição insuficiente para a venda")