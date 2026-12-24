from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.boleta import BoletaCreate, BoletaResponse
from app.services import boleta as service

router = APIRouter(prefix="/boletas", tags=["boletas"])


@router.post(
    "",
    response_model=BoletaResponse,
    status_code=201,
)
def criar(
    dados: BoletaCreate,
    db: Session = Depends(get_db),
):
    [boleta] = service.criar_boletas(db, [dados])
    return boleta
