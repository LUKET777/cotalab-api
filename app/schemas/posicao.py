from decimal import Decimal

from pydantic import BaseModel


class PosicaoResponse(BaseModel):
    ativo_id: int
    ticker: str
    quantidade: Decimal
    preco_medio: Decimal
