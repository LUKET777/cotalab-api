from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class ItemCarteira(BaseModel):
    ativo_id: int
    ticker: str
    quantidade: Decimal
    preco_medio: Decimal
    preco_atual: Decimal
    data_preco: date
    valor: Decimal
    percentual_pl: Decimal


class CarteiraResponse(BaseModel):
    data: date
    itens: list[ItemCarteira]
    caixa: Decimal
    pl: Decimal
