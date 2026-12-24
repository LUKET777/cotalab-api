from datetime import date
from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Boleta(Base):
    __tablename__ = "boleta"

    id: Mapped[int] = mapped_column(primary_key=True)
    fundo_id: Mapped[int] = mapped_column(ForeignKey("fundo.id"))
    ativo_id: Mapped[int] = mapped_column(ForeignKey("ativo.id"))
    data: Mapped[date] = mapped_column()
    tipo: Mapped[str] = mapped_column(String(10))
    quantidade: Mapped[Decimal] = mapped_column(Numeric(18, 8))
    preco: Mapped[Decimal] = mapped_column(Numeric(18, 8))
