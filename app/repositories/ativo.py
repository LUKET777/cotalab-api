from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Ativo


def listar(db: Session) -> list[Ativo]:
    return list(db.scalars(select(Ativo).order_by(Ativo.id)))


def buscar_por_id(db: Session, ativo_id: int) -> Ativo | None:
    return db.get(Ativo, ativo_id)


def buscar_por_ticker(db: Session, ticker: str) -> Ativo | None:
    return db.scalar(select(Ativo).where(Ativo.ticker == ticker))


def criar(db: Session, ativo: Ativo) -> Ativo:
    db.add(ativo)
    db.commit()
    db.refresh(ativo)
    return ativo


def salvar(db: Session, ativo: Ativo) -> Ativo:
    db.commit()
    db.refresh(ativo)
    return ativo


def excluir(db: Session, ativo: Ativo) -> None:
    db.delete(ativo)
    db.commit()
