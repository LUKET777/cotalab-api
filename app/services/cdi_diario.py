from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models import CdiDiario
from app.repositories import cdi_diario as repository


def gravar_cdi(db: Session, data: date, taxa: Decimal) -> str:
    registro = repository.buscar_por_data(db, data)

    if registro is None:
        db.add(CdiDiario(data=data, taxa=taxa))
        resultado = "criado"
    else:
        registro.taxa = taxa
        resultado = "atualizado"

    db.commit()
    return resultado
