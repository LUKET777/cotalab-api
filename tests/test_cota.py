"""O caso de teste do estudo de domínio (PP-7), centavo a centavo."""

from decimal import Decimal

import pytest

PRECOS = {  # ticker: preço nos 5 dias
    "ALFA3": ["20", "22", "24", "26", "25"],
    "BETA4": ["60", "58", "62", "70", "68"],
    "GAMA": ["1000", "1000", "1000", "1000", "1000"],
}
QUANTIDADES = {"ALFA3": "1000", "BETA4": "500", "GAMA": "40"}
DIAS = ["2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11"]
ESPERADO = [  # (PL, cota) da planilha
    ("100000.00", "1.00000000"),
    ("101000.00", "1.01000000"),
    ("126000.00", "1.05000000"),
    ("132000.00", "1.10000000"),
    ("130000.00", "1.08333333"),
]


def movimentar(cliente, data, cotista, tipo, valor):
    return cliente.post(
        "/fundos/1/movimentacoes",
        json={"data": data, "cotista": cotista, "tipo": tipo, "valor": valor},
    )


def preco(cliente, ativo_id, data, valor):
    resposta = cliente.put(
        "/precos", json={"ativo_id": ativo_id, "data": data, "preco": valor}
    )
    assert resposta.status_code == 200


def cotas(cliente):
    return [
        (Decimal(c["pl"]), Decimal(c["valor_cota"]))
        for c in cliente.get("/fundos/1/cotas").json()
    ]


def esperado(linhas):
    return [(Decimal(pl), Decimal(cota)) for pl, cota in linhas]


@pytest.fixture
def planilha(cliente):
    assert movimentar(cliente, DIAS[0], "Ana", "aplicacao", "100000").status_code == 201
    for ativo_id, ticker in enumerate(PRECOS, start=1):
        cliente.post("/ativos", json={"ticker": ticker, "nome": ticker, "tipo": "acao"})
        for dia, valor in zip(DIAS, PRECOS[ticker]):
            preco(cliente, ativo_id, dia, valor)
        resposta = cliente.post(
            "/boletas",
            json={
                "fundo_id": 1,
                "ativo_id": ativo_id,
                "data": DIAS[0],
                "tipo": "compra",
                "quantidade": QUANTIDADES[ticker],
                "preco": PRECOS[ticker][0],
            },
        )
        assert resposta.status_code == 201
    resposta = movimentar(cliente, DIAS[2], "Diego", "aplicacao", "21000")
    assert Decimal(resposta.json()["quantidade_cotas"]) == 20000
    return cliente


def test_reproduz_a_planilha(planilha):
    assert cotas(planilha) == esperado(ESPERADO)


def test_resgate_muda_a_quantidade_de_cotas_e_nao_a_cota(planilha):
    resposta = movimentar(planilha, DIAS[4], "Diego", "resgate", "10833.33")

    assert resposta.status_code == 201
    pl, cota = cotas(planilha)[-1]
    assert cota == Decimal("1.08333333")
    assert pl == Decimal("119166.67")


def test_resgate_total_com_diferenca_de_arredondamento(planilha):
    resposta = movimentar(planilha, DIAS[4], "Diego", "resgate", "21666.67")

    assert resposta.status_code == 201
    assert Decimal(resposta.json()["quantidade_cotas"]) == 20000


def test_nao_resgata_mais_que_o_saldo(planilha):
    resposta = movimentar(planilha, DIAS[4], "Diego", "resgate", "30000")

    assert resposta.status_code == 409
    assert len(planilha.get("/fundos/1/movimentacoes").json()) == 2
    assert cotas(planilha) == esperado(ESPERADO)


def test_boleta_atrasada_recalcula_so_a_partir_da_data(planilha):
    # venda no dia 4 a 30 (acima do preço de 26): ganho de 400 nos dias 4 e 5
    resposta = planilha.post(
        "/boletas",
        json={
            "fundo_id": 1,
            "ativo_id": 1,
            "data": DIAS[3],
            "tipo": "venda",
            "quantidade": "100",
            "preco": "30",
        },
    )

    assert resposta.status_code == 201
    assert [pl for pl, _ in cotas(planilha)] == [
        Decimal(v) for v in ["100000", "101000", "126000", "132400", "130500"]
    ]


def test_corrigir_um_preco_recalcula(planilha):
    preco(planilha, 1, DIAS[4], "26")

    assert cotas(planilha)[-1][0] == Decimal("131000")


def test_carteira_marcada_a_mercado(planilha):
    carteira = planilha.get(f"/fundos/1/carteira?data={DIAS[4]}").json()

    assert Decimal(carteira["pl"]) == Decimal("130000")
    assert Decimal(carteira["caixa"]) == Decimal("31000")
    assert Decimal(carteira["itens"][0]["valor"]) == Decimal("25000")
    assert Decimal(carteira["itens"][0]["percentual_pl"]) == Decimal("19.23")


def test_fundo_sem_cotistas_nao_tem_cota(cliente):
    assert cliente.get("/fundos/1/cotas").json() == []
    assert cliente.get("/fundos/1/rentabilidade").json()["data"] is None
