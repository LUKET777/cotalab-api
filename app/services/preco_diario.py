from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models import PrecoDiario
from app.repositories import fundo as fundo_repository
from app.repositories import preco_diario as repository
from app.services import cota


def gravar_preco(db: Session, ativo_id: int, data: date, preco: Decimal) -> str:
    """Grava ou atualiza o preço e refaz a cota dos fundos a partir da data."""
    registro = repository.buscar_por_ativo_e_data(db, ativo_id, data)

    if registro is None:
        db.add(PrecoDiario(ativo_id=ativo_id, data=data, preco=preco))
        resultado = "criado"
    else:
        registro.preco = preco
        resultado = "atualizado"

    db.flush()
    try:
        for fundo in fundo_repository.listar(db):
            cota.recalcular(db, fundo.id, data)
    except Exception:
        db.rollback()
        raise
    db.commit()
    return resultado
