from datetime import date
from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class CotaDiaria(Base):
    __tablename__ = "cota_diaria"
    __table_args__ = (UniqueConstraint("fundo_id", "data"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    fundo_id: Mapped[int] = mapped_column(ForeignKey("fundo.id"))
    data: Mapped[date] = mapped_column()
    pl: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    valor_cota: Mapped[Decimal] = mapped_column(Numeric(18, 8))
