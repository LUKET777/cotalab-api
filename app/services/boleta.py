from decimal import Decimal

from sqlalchemy.orm import Session

from app.errors import ErroDeNegocio, NaoEncontrado
from app.models import Boleta
from app.repositories import ativo as ativo_repository
from app.repositories import boleta as repository
from app.schemas.boleta import BoletaCreate
from app.services import cota
from app.services import fundo as fundo_service


class AtivoNaoEncontrado(NaoEncontrado):
    mensagem = "Ativo não encontrado"


class PosicaoInsuficiente(ErroDeNegocio):
    mensagem = "Posição insuficiente para a venda"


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


def listar(db: Session, fundo_id: int, usuario_id: int) -> list[Boleta]:
    fundo_service.buscar_do_usuario(db, fundo_id, usuario_id)
    return repository.listar_do_fundo(db, fundo_id)


def criar_boletas(
    db: Session, lista: list[BoletaCreate], usuario_id: int
) -> list[Boleta]:
    """Grava todas ou nenhuma, e recalcula a cota a partir da boleta mais antiga."""
    novas: list[Boleta] = []
    fundos = sorted({d.fundo_id for d in lista})
    try:
        for fundo_id in fundos:
            fundo_service.buscar_do_usuario(db, fundo_id, usuario_id, travar=True)
        for dados in lista:
            if ativo_repository.buscar_por_id(db, dados.ativo_id) is None:
                raise AtivoNaoEncontrado
            nova = Boleta(**dados.model_dump())
            if nova.tipo == "venda":
                anteriores = repository.listar_por_posicao(
                    db, nova.fundo_id, nova.ativo_id
                )
                if fica_negativa([*anteriores, nova]):
                    raise PosicaoInsuficiente
            repository.adicionar(db, nova)
            novas.append(nova)
        for fundo_id in fundos:
            cota.recalcular(
                db, fundo_id, min(d.data for d in lista if d.fundo_id == fundo_id)
            )
    except Exception:
        db.rollback()
        raise
    db.commit()
    for boleta in novas:
        db.refresh(boleta)
    return novas
