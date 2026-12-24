from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class UsoIa(Base):
    """Uma linha por chamada à IA: serve para o limite diário e para o custo."""

    __tablename__ = "uso_ia"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.id"), index=True)
    dia: Mapped[date] = mapped_column()
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    recurso: Mapped[str] = mapped_column(String(20))  # assistente ou nota
    modelo: Mapped[str] = mapped_column(String(60))
    tokens_entrada: Mapped[int] = mapped_column(default=0)
    tokens_saida: Mapped[int] = mapped_column(default=0)
    custo_usd: Mapped[Decimal] = mapped_column(Numeric(12, 6), default=Decimal("0"))
