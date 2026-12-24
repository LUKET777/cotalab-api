from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class PrecoCreate(BaseModel):
    ativo_id: int
    data: date
    preco: Decimal = Field(gt=0, max_digits=18, decimal_places=8)

    @field_validator("data")
    @classmethod
    def data_nao_futura(cls, valor: date) -> date:
        if valor > date.today():
            raise ValueError("a data não pode ser futura")
        return valor
