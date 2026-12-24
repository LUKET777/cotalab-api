from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Fundo


def buscar_por_id(db: Session, fundo_id: int) -> Fundo | None:
    return db.get(Fundo, fundo_id)


def travar(db: Session, fundo_id: int) -> Fundo | None:
    """SELECT ... FOR UPDATE: duas operações no mesmo fundo esperam a vez."""
    return db.scalar(select(Fundo).where(Fundo.id == fundo_id).with_for_update())


def listar_do_usuario(db: Session, usuario_id: int) -> list[Fundo]:
    consulta = select(Fundo).where(Fundo.usuario_id == usuario_id).order_by(Fundo.id)
    return list(db.scalars(consulta))


def listar(db: Session) -> list[Fundo]:
    return list(db.scalars(select(Fundo).order_by(Fundo.id)))


def adicionar(db: Session, fundo: Fundo) -> None:
    db.add(fundo)
