from decimal import Decimal

import pytest

# mesmas boletas da aba PrecoMedio da planilha
BOLETAS = [
    ("2026-12-01", "compra", "100", "10"),
    ("2026-12-02", "compra", "300", "14"),
    ("2026-12-03", "venda", "100", "20"),
    ("2026-12-04", "compra", "100", "17"),
    ("2026-12-07", "venda", "400", "22"),
    ("2026-12-08", "compra", "50", "9"),
]


@pytest.fixture
def carteira(cliente):
    cliente.post("/ativos", json={"ticker": "ALFA3", "nome": "Alfa", "tipo": "acao"})
    for data, tipo, quantidade, preco in BOLETAS:
        resposta = cliente.post(
            "/boletas",
            json={
                "fundo_id": 1,
                "ativo_id": 1,
                "data": data,
                "tipo": tipo,
                "quantidade": quantidade,
                "preco": preco,
            },
        )
        assert resposta.status_code == 201
    return cliente


@pytest.mark.parametrize(
    "data, quantidade, preco_medio",
    [
        ("2026-12-02", "400", "13"),  # várias compras
        ("2026-12-03", "300", "13"),  # venda parcial
        ("2026-12-04", "400", "14"),  # compra depois da venda
        ("2026-12-08", "50", "9"),  # recomeça depois de zerar
    ],
)
def test_posicao_na_data(carteira, data, quantidade, preco_medio):
    resposta = carteira.get(f"/fundos/1/posicao?data={data}")

    assert resposta.status_code == 200
    [posicao] = resposta.json()
    assert posicao["ticker"] == "ALFA3"
    assert Decimal(posicao["quantidade"]) == Decimal(quantidade)
    assert Decimal(posicao["preco_medio"]) == Decimal(preco_medio)


def test_venda_total_tira_o_ativo_da_posicao(carteira):
    assert carteira.get("/fundos/1/posicao?data=2026-12-07").json() == []


def test_fundo_inexistente(cliente):
    resposta = cliente.get("/fundos/99/posicao?data=2026-12-08")

    assert resposta.status_code == 404
