from datetime import date
from decimal import Decimal

from sqlalchemy import Numeric
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class CdiDiario(Base):
    __tablename__ = "cdi_diario"

    id: Mapped[int] = mapped_column(primary_key=True)
    data: Mapped[date] = mapped_column(unique=True)
    taxa: Mapped[Decimal] = mapped_column(Numeric(18, 8))
