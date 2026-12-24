from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CdiDiario


def buscar_por_data(db: Session, data: date) -> CdiDiario | None:
    consulta = select(CdiDiario).where(CdiDiario.data == data)
    return db.scalar(consulta)


def listar_entre(db: Session, depois_de: date, ate: date) -> list[CdiDiario]:
    consulta = (
        select(CdiDiario)
        .where(CdiDiario.data > depois_de, CdiDiario.data <= ate)
        .order_by(CdiDiario.data)
    )
    return list(db.scalars(consulta))
