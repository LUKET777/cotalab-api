from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

TipoAtivo = Literal["acao", "titulo_publico", "cdb"]


class AtivoCreate(BaseModel):
    ticker: str = Field(min_length=1, max_length=10)
    nome: str = Field(min_length=1, max_length=100)
    tipo: TipoAtivo

    @field_validator("ticker")
    @classmethod
    def ticker_maiusculo(cls, valor: str) -> str:
        return valor.upper()


class AtivoUpdate(BaseModel):
    ticker: str | None = Field(default=None, min_length=1, max_length=10)
    nome: str | None = Field(default=None, min_length=1, max_length=100)
    tipo: TipoAtivo | None = None

    @field_validator("ticker")
    @classmethod
    def ticker_maiusculo(cls, valor: str | None) -> str | None:
        if valor is None:
            return None
        return valor.upper()


class AtivoResponse(AtivoCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
