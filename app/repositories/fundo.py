from sqlalchemy.orm import Session

from app.models import Fundo


def buscar_por_id(db: Session, fundo_id: int) -> Fundo | None:
    return db.get(Fundo, fundo_id)