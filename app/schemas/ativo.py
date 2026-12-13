from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

TipoAtivo = Literal["acao", "titulo_publico", "cdb"]


class AtivoCreate(BaseModel):
    ticker: str = Field(min_length=1, max_length=10)
    nome: str = Field(min_length=1, max_length=100)
    tipo: TipoAtivo


class AtivoUpdate(BaseModel):
    ticker: str | None = Field(default=None, min_length=1, max_length=10)
    nome: str | None = Field(default=None, min_length=1, max_length=100)
    tipo: TipoAtivo | None = None


class AtivoResponse(AtivoCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int