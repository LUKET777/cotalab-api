from datetime import date

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import CotaDiaria


def listar(db: Session, fundo_id: int, inicio: date | None = None) -> list[CotaDiaria]:
    consulta = select(CotaDiaria).where(CotaDiaria.fundo_id == fundo_id)
    if inicio:
        consulta = consulta.where(CotaDiaria.data >= inicio)
    return list(db.scalars(consulta.order_by(CotaDiaria.data)))


def ultima_antes(db: Session, fundo_id: int, data: date) -> CotaDiaria | None:
    consulta = (
        select(CotaDiaria)
        .where(CotaDiaria.fundo_id == fundo_id, CotaDiaria.data < data)
        .order_by(CotaDiaria.data.desc())
        .limit(1)
    )
    return db.scalar(consulta)


def apagar_a_partir_de(db: Session, fundo_id: int, data: date) -> None:
    db.execute(
        delete(CotaDiaria).where(CotaDiaria.fundo_id == fundo_id, CotaDiaria.data >= data)
    )


def adicionar(db: Session, cota: CotaDiaria) -> None:
    db.add(cota)
