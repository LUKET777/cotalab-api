from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class CotaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    data: date
    pl: Decimal
    valor_cota: Decimal
    cdi_acumulado: Decimal | None = None  # % desde a primeira cota do período
