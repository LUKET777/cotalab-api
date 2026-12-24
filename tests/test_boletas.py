from datetime import date, timedelta

import pytest


@pytest.fixture
def boletar(cliente):
    cliente.post("/ativos", json={"ticker": "ALFA3", "nome": "Alfa", "tipo": "acao"})

    def enviar(tipo, quantidade, data=None, preco="10.00"):
        return cliente.post(
            "/boletas",
            json={
                "fundo_id": 1,
                "ativo_id": 1,
                "data": str(data or date.today()),
                "tipo": tipo,
                "quantidade": quantidade,
                "preco": preco,
            },
        )

    return enviar


def test_nao_vende_mais_que_a_posicao(boletar):
    boletar("compra", "100")

    resposta = boletar("venda", "101")

    assert resposta.status_code == 409


def test_vende_a_posicao_inteira(boletar):
    boletar("compra", "100")

    resposta = boletar("venda", "100")

    assert resposta.status_code == 201


def test_nao_vende_com_data_anterior_a_compra(boletar):
    boletar("compra", "100")

    resposta = boletar("venda", "50", data=date.today() - timedelta(days=1))

    assert resposta.status_code == 409


def test_nao_aceita_data_futura(boletar):
    resposta = boletar("compra", "100", data=date.today() + timedelta(days=1))

    assert resposta.status_code == 422
    assert resposta.json()["detail"][0]["mensagem"] == "a data não pode ser futura"


def test_quantidade_e_preco_em_decimal(boletar):
    # com float, 0.1 + 0.2 não é exatamente 0.3
    boletar("compra", "0.1")
    resposta = boletar("compra", "0.2", preco="10.12345678")

    assert resposta.json()["preco"] == "10.12345678"
    assert boletar("venda", "0.3").status_code == 201
