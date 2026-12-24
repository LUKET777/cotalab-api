from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Usuario


def buscar_por_id(db: Session, usuario_id: int) -> Usuario | None:
    return db.get(Usuario, usuario_id)


def buscar_por_email(db: Session, email: str) -> Usuario | None:
    return db.scalar(select(Usuario).where(Usuario.email == email))


def travar(db: Session, usuario_id: int) -> None:
    db.execute(select(Usuario.id).where(Usuario.id == usuario_id).with_for_update())


def criar(db: Session, usuario: Usuario) -> Usuario:
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario
