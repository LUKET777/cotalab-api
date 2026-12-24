from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import UsoIa


def contar_do_dia(db: Session, usuario_id: int, dia: date) -> int:
    consulta = select(func.count(UsoIa.id)).where(
        UsoIa.usuario_id == usuario_id, UsoIa.dia == dia
    )
    return db.scalar(consulta)


def listar_do_usuario(db: Session, usuario_id: int, limite: int = 50) -> list[UsoIa]:
    consulta = (
        select(UsoIa)
        .where(UsoIa.usuario_id == usuario_id)
        .order_by(UsoIa.id.desc())
        .limit(limite)
    )
    return list(db.scalars(consulta))
