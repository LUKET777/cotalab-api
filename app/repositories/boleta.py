from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Boleta


def listar_por_posicao(db: Session, fundo_id: int, ativo_id: int) -> list[Boleta]:
    consulta = select(Boleta).where(
        Boleta.fundo_id == fundo_id,
        Boleta.ativo_id == ativo_id,
    )
    return list(db.scalars(consulta))


def adicionar(db: Session, boleta: Boleta) -> None:
    db.add(boleta)
    db.flush()  # envia ao banco sem confirmar: o service decide o commit


def listar_do_fundo(db: Session, fundo_id: int) -> list[Boleta]:
    consulta = (
        select(Boleta)
        .where(Boleta.fundo_id == fundo_id)
        .order_by(Boleta.data.desc(), Boleta.id.desc())
    )
    return list(db.scalars(consulta))


def listar_do_fundo_ate(db: Session, fundo_id: int, data: date) -> list[Boleta]:
    consulta = select(Boleta).where(
        Boleta.fundo_id == fundo_id,
        Boleta.data <= data,
    )
    return list(db.scalars(consulta))
