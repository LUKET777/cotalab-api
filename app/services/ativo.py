from sqlalchemy.orm import Session

from app.models import Ativo
from app.repositories import ativo as repository
from app.schemas.ativo import AtivoCreate


class TickerDuplicado(Exception):
    pass


def criar_ativo(db: Session, dados: AtivoCreate) -> Ativo:
    if repository.buscar_por_ticker(db, dados.ticker):
        raise TickerDuplicado
    return repository.criar(db, Ativo(**dados.model_dump()))