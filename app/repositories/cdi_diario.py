from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CdiDiario


def buscar_por_data(db: Session, data: date) -> CdiDiario | None:
    consulta = select(CdiDiario).where(CdiDiario.data == data)
    return db.scalar(consulta)