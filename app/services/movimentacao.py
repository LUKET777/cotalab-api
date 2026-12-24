from sqlalchemy.orm import Session

from app.models import MovimentacaoCotista
from app.repositories import movimentacao as repository
from app.schemas.movimentacao import MovimentacaoCreate
from app.services import cota
from app.services import fundo as fundo_service


def listar(db: Session, fundo_id: int, usuario_id: int) -> list[MovimentacaoCotista]:
    fundo_service.buscar_do_usuario(db, fundo_id, usuario_id)
    return repository.listar_do_fundo(db, fundo_id)


def criar(
    db: Session, fundo_id: int, dados: MovimentacaoCreate, usuario_id: int
) -> MovimentacaoCotista:
    fundo_service.buscar_do_usuario(db, fundo_id, usuario_id, travar=True)
    nova = MovimentacaoCotista(fundo_id=fundo_id, **dados.model_dump())
    repository.adicionar(db, nova)
    try:
        cota.recalcular(db, fundo_id, dados.data)
    except Exception:
        db.rollback()
        raise
    db.commit()
    db.refresh(nova)
    return nova
