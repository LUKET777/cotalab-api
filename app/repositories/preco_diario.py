from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import PrecoDiario


def buscar_por_ativo_e_data(db: Session, ativo_id: int, data: date) -> PrecoDiario | None:
    consulta = select(PrecoDiario).where(
        PrecoDiario.ativo_id == ativo_id,
        PrecoDiario.data == data,
    )
    return db.scalar(consulta)


def listar_dos_ativos(db: Session, ativo_ids: list[int]) -> list[PrecoDiario]:
    consulta = (
        select(PrecoDiario)
        .where(PrecoDiario.ativo_id.in_(ativo_ids))
        .order_by(PrecoDiario.data)
    )
    return list(db.scalars(consulta))
