from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import MovimentacaoCotista


def listar_do_fundo(db: Session, fundo_id: int) -> list[MovimentacaoCotista]:
    consulta = (
        select(MovimentacaoCotista)
        .where(MovimentacaoCotista.fundo_id == fundo_id)
        .order_by(MovimentacaoCotista.data, MovimentacaoCotista.id)
    )
    return list(db.scalars(consulta))


def adicionar(db: Session, movimentacao: MovimentacaoCotista) -> None:
    db.add(movimentacao)
    db.flush()
