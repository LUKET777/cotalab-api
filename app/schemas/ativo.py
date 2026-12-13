from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AtivoCreate(BaseModel):
    ticker: str = Field(min_length=1, max_length=10)
    nome: str = Field(min_length=1, max_length=100)
    tipo: Literal["acao", "titulo_publico", "cdb"]


class AtivoResponse(AtivoCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int