from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models import PrecoDiario
from app.repositories import preco_diario as repository


def gravar_preco(db: Session, ativo_id: int, data: date, preco: Decimal) -> str:
    registro = repository.buscar_por_ativo_e_data(db, ativo_id, data)

    if registro is None:
        db.add(PrecoDiario(ativo_id=ativo_id, data=data, preco=preco))
        resultado = "criado"
    else:
        registro.preco = preco
        resultado = "atualizado"

    db.commit()
    return resultado