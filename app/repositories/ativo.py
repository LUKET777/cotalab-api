from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Ativo


def buscar_por_ticker(db: Session, ticker: str) -> Ativo | None:
    return db.scalar(select(Ativo).where(Ativo.ticker == ticker))


def criar(db: Session, ativo: Ativo) -> Ativo:
    db.add(ativo)
    db.commit()
    db.refresh(ativo)
    return ativo