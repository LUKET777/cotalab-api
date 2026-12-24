from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Pergunta(BaseModel):
    pergunta: str = Field(min_length=3, max_length=1000)


class ItemExtraido(BaseModel):
    """Formato pedido ao modelo. Números vêm como texto para não passarem por float."""

    operacao: Literal["compra", "venda"]
    ticker: str
    quantidade: str
    preco: str


class NotaExtraida(BaseModel):
    data_pregao: str
    itens: list[ItemExtraido]


class ItemNota(BaseModel):
    """Validação do que o modelo devolveu."""

    tipo: Literal["compra", "venda"]
    ticker: str = Field(min_length=1, max_length=10)
    quantidade: Decimal = Field(gt=0, max_digits=18, decimal_places=8)
    preco: Decimal = Field(gt=0, max_digits=18, decimal_places=8)
    ativo_id: int | None = None  # None = ticker ainda não cadastrado


class NotaResponse(BaseModel):
    data: date
    itens: list[ItemNota] = Field(min_length=1, max_length=100)


class UsoIaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    criado_em: datetime
    recurso: str
    modelo: str
    tokens_entrada: int
    tokens_saida: int
    custo_usd: Decimal
