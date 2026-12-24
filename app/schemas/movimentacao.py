from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class MovimentacaoCreate(BaseModel):
    cotista: str = Field(min_length=1, max_length=100)
    data: date
    tipo: Literal["aplicacao", "resgate"]
    valor: Decimal = Field(gt=0, max_digits=18, decimal_places=2)

    @field_validator("data")
    @classmethod
    def data_nao_futura(cls, valor: date) -> date:
        if valor > date.today():
            raise ValueError("a data não pode ser futura")
        return valor


class MovimentacaoResponse(MovimentacaoCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    quantidade_cotas: Decimal | None
