from decimal import Decimal

from sqlalchemy.orm import Session

from app.models import Boleta
from app.repositories import ativo as ativo_repository
from app.repositories import boleta as repository
from app.repositories import fundo as fundo_repository
from app.schemas.boleta import BoletaCreate


class FundoNaoEncontrado(Exception):
    pass


class AtivoNaoEncontrado(Exception):
    pass


class PosicaoInsuficiente(Exception):
    pass


def calcular_posicao(boletas: list[Boleta]) -> Decimal:
    posicao = Decimal("0")
    for boleta in boletas:
        if boleta.tipo == "compra":
            posicao += boleta.quantidade
        else:
            posicao -= boleta.quantidade
    return posicao


def fica_negativa(boletas: list[Boleta]) -> bool:
    # ordena por data; no mesmo dia, as compras vêm antes das vendas
    em_ordem = sorted(boletas, key=lambda b: (b.data, b.tipo == "venda"))
    return any(
        calcular_posicao(em_ordem[:fim]) < 0 for fim in range(1, len(em_ordem) + 1)
    )


def criar_boleta(db: Session, dados: BoletaCreate) -> Boleta:
    if fundo_repository.buscar_por_id(db, dados.fundo_id) is None:
        raise FundoNaoEncontrado
    if ativo_repository.buscar_por_id(db, dados.ativo_id) is None:
        raise AtivoNaoEncontrado

    nova = Boleta(**dados.model_dump())
    if nova.tipo == "venda":
        anteriores = repository.listar_por_posicao(db, nova.fundo_id, nova.ativo_id)
        if fica_negativa([*anteriores, nova]):
            raise PosicaoInsuficiente
    return repository.criar(db, nova)