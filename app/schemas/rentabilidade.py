from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class Periodo(BaseModel):
    inicio: date
    fundo: Decimal  # em %
    cdi: Decimal | None
    percentual_do_cdi: Decimal | None


class RentabilidadeResponse(BaseModel):
    data: date | None
    no_dia: Periodo | None = None
    no_mes: Periodo | None = None
    doze_meses: Periodo | None = None
    acumulado: Periodo | None = None
