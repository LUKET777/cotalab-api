from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models import Boleta
from app.repositories import ativo as ativo_repository
from app.repositories import boleta as boleta_repository
from app.repositories import fundo as fundo_repository
from app.schemas.posicao import PosicaoResponse

OITO_CASAS = Decimal("0.00000001")


class FundoNaoEncontrado(Exception):
    pass


def calcular_preco_medio(boletas: list[Boleta]) -> tuple[Decimal, Decimal]:
    quantidade = Decimal("0")
    preco_medio = Decimal("0")
    # ordena por data; no mesmo dia, as compras vêm antes das vendas
    for boleta in sorted(boletas, key=lambda b: (b.data, b.tipo == "venda")):
        if boleta.tipo == "compra":
            total_pago = quantidade * preco_medio + boleta.quantidade * boleta.preco
            quantidade += boleta.quantidade
            preco_medio = total_pago / quantidade
        else:
            quantidade -= boleta.quantidade
            if quantidade == 0:
                preco_medio = Decimal("0")
    return quantidade, preco_medio.quantize(OITO_CASAS)


def posicao_do_fundo(db: Session, fundo_id: int, data: date) -> list[PosicaoResponse]:
    if fundo_repository.buscar_por_id(db, fundo_id) is None:
        raise FundoNaoEncontrado

    por_ativo: dict[int, list[Boleta]] = {}
    for boleta in boleta_repository.listar_do_fundo_ate(db, fundo_id, data):
        por_ativo.setdefault(boleta.ativo_id, []).append(boleta)

    posicoes = []
    for ativo_id, boletas in sorted(por_ativo.items()):
        quantidade, preco_medio = calcular_preco_medio(boletas)
        if quantidade == 0:
            continue
        ativo = ativo_repository.buscar_por_id(db, ativo_id)
        posicoes.append(
            PosicaoResponse(
                ativo_id=ativo_id,
                ticker=ativo.ticker,
                quantidade=quantidade,
                preco_medio=preco_medio,
            )
        )
    return posicoes