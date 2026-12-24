from datetime import date
from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class MovimentacaoCotista(Base):
    __tablename__ = "movimentacao_cotista"

    id: Mapped[int] = mapped_column(primary_key=True)
    fundo_id: Mapped[int] = mapped_column(ForeignKey("fundo.id"))
    cotista: Mapped[str] = mapped_column(String(100))
    data: Mapped[date] = mapped_column()
    tipo: Mapped[str] = mapped_column(String(20))
    valor: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    # fica vazia até existir cota para a data (preenchida pelo recálculo)
    quantidade_cotas: Mapped[Decimal | None] = mapped_column(Numeric(18, 8))
