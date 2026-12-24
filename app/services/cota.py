"""O coração do projeto: PL, cota diária e quantidade de cotas.

PL = soma(posição x preço) + caixa        cota = PL / quantidade de cotas
"""

from collections import defaultdict
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy.orm import Session

from app.errors import ErroDeNegocio
from app.models import Boleta, CotaDiaria, MovimentacaoCotista
from app.repositories import boleta as boleta_repository
from app.repositories import cota_diaria as cota_repository
from app.repositories import movimentacao as movimentacao_repository
from app.repositories import preco_diario as preco_repository

ZERO = Decimal("0")
COTA_INICIAL = Decimal("1")
OITO_CASAS = Decimal("0.00000001")
CENTAVOS = Decimal("0.01")


class ResgateMaiorQueSaldo(ErroDeNegocio):
    mensagem = "Resgate maior que o saldo de cotas do cotista"


class CotaInvalida(ErroDeNegocio):
    mensagem = "O fundo ficaria com cota zero ou negativa em um dia com movimentação"


def arredondar(valor: Decimal, casas: Decimal) -> Decimal:
    return valor.quantize(casas, rounding=ROUND_HALF_UP)


def aplicar_boleta(
    boleta: Boleta, posicao: dict[int, Decimal], caixa: Decimal
) -> Decimal:
    """Compra: entra ativo e sai dinheiro. Venda: o contrário. O PL não muda."""
    sinal = 1 if boleta.tipo == "compra" else -1
    posicao[boleta.ativo_id] += sinal * boleta.quantidade
    return caixa - sinal * boleta.quantidade * boleta.preco


def recalcular(db: Session, fundo_id: int, desde: date | None = None) -> None:
    """Refaz a cota diária a partir de `desde` (tudo, se for None).

    Não faz commit: quem chama decide, para a operação inteira valer ou não.
    """
    boletas = boleta_repository.listar_do_fundo(db, fundo_id)
    movimentacoes = movimentacao_repository.listar_do_fundo(db, fundo_id)
    ativos = sorted({b.ativo_id for b in boletas})
    precos = preco_repository.listar_dos_ativos(db, ativos) if ativos else []

    if desde is None:
        desde = date.min

    boletas_por_dia: dict[date, list[Boleta]] = defaultdict(list)
    for boleta in boletas:
        boletas_por_dia[boleta.data].append(boleta)
    movimentos_por_dia: dict[date, list[MovimentacaoCotista]] = defaultdict(list)
    for movimentacao in movimentacoes:
        movimentos_por_dia[movimentacao.data].append(movimentacao)
    precos_por_dia: dict[date, list] = defaultdict(list)
    for preco in precos:
        precos_por_dia[preco.data].append(preco)

    dias = sorted({*boletas_por_dia, *movimentos_por_dia, *precos_por_dia})

    caixa = ZERO
    quantidade_cotas = ZERO
    posicao: dict[int, Decimal] = defaultdict(Decimal)
    ultimo_preco: dict[int, Decimal] = {}
    saldo_cotista: dict[str, Decimal] = defaultdict(Decimal)

    anterior = (
        None if desde == date.min else cota_repository.ultima_antes(db, fundo_id, desde)
    )
    ultima_cota = anterior.valor_cota if anterior else None
    cota_repository.apagar_a_partir_de(db, fundo_id, desde)

    for dia in dias:
        # preço da boleta só vale enquanto o ativo não tem preço de mercado
        for boleta in boletas_por_dia.get(dia, []):
            ultimo_preco.setdefault(boleta.ativo_id, boleta.preco)
        for preco in precos_por_dia.get(dia, []):
            ultimo_preco[preco.ativo_id] = preco.preco
        for boleta in boletas_por_dia.get(dia, []):
            caixa = aplicar_boleta(boleta, posicao, caixa)

        do_dia = movimentos_por_dia.get(dia, [])

        if dia < desde:
            # dias antigos já foram calculados: só reconstrói o estado
            for m in do_dia:
                sinal = 1 if m.tipo == "aplicacao" else -1
                caixa += sinal * m.valor
                quantidade_cotas += sinal * m.quantidade_cotas
                saldo_cotista[m.cotista] += sinal * m.quantidade_cotas
            continue

        valor_dos_ativos = sum(
            (qtd * ultimo_preco[ativo] for ativo, qtd in posicao.items()), ZERO
        )

        if do_dia:
            # a cota do dia é calculada ANTES do dinheiro entrar ou sair
            if quantidade_cotas > 0:
                cota_do_dia = (valor_dos_ativos + caixa) / quantidade_cotas
            else:
                cota_do_dia = ultima_cota or COTA_INICIAL
            cota_do_dia = arredondar(cota_do_dia, OITO_CASAS)
            if cota_do_dia <= 0:
                raise CotaInvalida

            for m in do_dia:
                cotas = arredondar(m.valor / cota_do_dia, OITO_CASAS)
                if m.tipo == "aplicacao":
                    caixa += m.valor
                    quantidade_cotas += cotas
                    saldo_cotista[m.cotista] += cotas
                else:
                    saldo = saldo_cotista[m.cotista]
                    # diferença menor que 1 centavo = resgate total
                    if abs(cotas - saldo) * cota_do_dia < CENTAVOS:
                        cotas = saldo
                    if cotas > saldo:
                        raise ResgateMaiorQueSaldo
                    caixa -= m.valor
                    quantidade_cotas -= cotas
                    saldo_cotista[m.cotista] -= cotas
                m.quantidade_cotas = cotas

        if quantidade_cotas <= 0:
            continue  # sem cotistas não existe cota

        pl = valor_dos_ativos + caixa
        ultima_cota = arredondar(pl / quantidade_cotas, OITO_CASAS)
        cota_repository.adicionar(
            db,
            CotaDiaria(
                fundo_id=fundo_id,
                data=dia,
                pl=arredondar(pl, CENTAVOS),
                valor_cota=ultima_cota,
            ),
        )
    db.flush()


def caixa_e_cotas(db: Session, fundo_id: int, data: date) -> tuple[Decimal, Decimal]:
    caixa = ZERO
    cotas = ZERO
    for b in boleta_repository.listar_do_fundo_ate(db, fundo_id, data):
        sinal = -1 if b.tipo == "compra" else 1
        caixa += sinal * b.quantidade * b.preco
    for m in movimentacao_repository.listar_do_fundo(db, fundo_id):
        if m.data <= data:
            sinal = 1 if m.tipo == "aplicacao" else -1
            caixa += sinal * m.valor
            cotas += sinal * (m.quantidade_cotas or ZERO)
    return caixa, cotas
