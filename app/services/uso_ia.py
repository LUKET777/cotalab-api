"""Limite diário e custo das chamadas à IA."""

from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.config import settings
from app.errors import ErroDeNegocio
from app.models import UsoIa
from app.repositories import uso_ia as repository
from app.repositories import usuario as usuario_repository

UM_MILHAO = Decimal("1000000")


class LimiteDiario(ErroDeNegocio):
    status = 429
    mensagem = "Você atingiu o limite diário de uso da IA. Tente novamente amanhã."


def reservar(db: Session, usuario_id: int, recurso: str) -> UsoIa:
    """Grava o uso ANTES de chamar a IA, para pedidos simultâneos não furarem o limite."""
    usuario_repository.travar(db, usuario_id)
    if (
        repository.contar_do_dia(db, usuario_id, date.today())
        >= settings.ia_limite_diario
    ):
        db.rollback()
        raise LimiteDiario
    uso = UsoIa(
        usuario_id=usuario_id,
        dia=date.today(),
        recurso=recurso,
        modelo=settings.ia_modelo,
        tokens_entrada=0,
        tokens_saida=0,
        custo_usd=Decimal("0"),
    )
    db.add(uso)
    db.commit()
    return uso


def somar(db: Session, uso: UsoIa, entrada: int, saida: int) -> None:
    uso.tokens_entrada += entrada
    uso.tokens_saida += saida
    uso.custo_usd = (
        uso.tokens_entrada * settings.ia_preco_entrada
        + uso.tokens_saida * settings.ia_preco_saida
    ) / UM_MILHAO
    db.commit()


def listar(db: Session, usuario_id: int) -> list[UsoIa]:
    return repository.listar_do_usuario(db, usuario_id)
