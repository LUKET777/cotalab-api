from sqlalchemy import select
from sqlalchemy.orm import Session
from datetime import date
from app.models import Boleta


def listar_por_posicao(db: Session, fundo_id: int, ativo_id: int) -> list[Boleta]:
    consulta = select(Boleta).where(
        Boleta.fundo_id == fundo_id,
        Boleta.ativo_id == ativo_id,
    )
    return list(db.scalars(consulta))


def criar(db: Session, boleta: Boleta) -> Boleta:
    db.add(boleta)
    db.commit()
    db.refresh(boleta)
    return boleta

def listar_do_fundo_ate(db: Session, fundo_id: int, data: date) -> list[Boleta]:
    consulta = select(Boleta).where(
        Boleta.fundo_id == fundo_id,
        Boleta.data <= data,
    )
    return list(db.scalars(consulta))