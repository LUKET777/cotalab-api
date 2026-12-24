from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

TipoBoleta = Literal["compra", "venda"]


class BoletaCreate(BaseModel):
    fundo_id: int
    ativo_id: int
    data: date
    tipo: TipoBoleta
    quantidade: Decimal = Field(gt=0, max_digits=18, decimal_places=8)
    preco: Decimal = Field(gt=0, max_digits=18, decimal_places=8)

    @field_validator("data")
    @classmethod
    def data_nao_futura(cls, valor: date) -> date:
        if valor > date.today():
            raise ValueError("a data não pode ser futura")
        return valor


class BoletaLote(BaseModel):
    boletas: list[BoletaCreate] = Field(min_length=1, max_length=100)


class BoletaResponse(BoletaCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
