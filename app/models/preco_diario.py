from datetime import date
from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class PrecoDiario(Base):
    __tablename__ = "preco_diario"
    __table_args__ = (UniqueConstraint("ativo_id", "data"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    ativo_id: Mapped[int] = mapped_column(ForeignKey("ativo.id"))
    data: Mapped[date] = mapped_column()
    preco: Mapped[Decimal] = mapped_column(Numeric(18, 8))
