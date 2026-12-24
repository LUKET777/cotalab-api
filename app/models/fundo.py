from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Fundo(Base):
    __tablename__ = "fundo"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100))
    # fundos antigos podem não ter dono; ninguém os enxerga até receberem um
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("usuario.id"))
