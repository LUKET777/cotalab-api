ALFA = {"ticker": "ALFA3", "nome": "Alfa", "tipo": "acao"}


def test_criar_ativo(cliente):
    resposta = cliente.post("/ativos", json=ALFA)

    assert resposta.status_code == 201
    assert resposta.json() == {**ALFA, "id": 1}


def test_criar_ativo_duplicado(cliente):
    cliente.post("/ativos", json=ALFA)

    resposta = cliente.post("/ativos", json={**ALFA, "ticker": "alfa3"})

    assert resposta.status_code == 409
    assert resposta.json() == {"detail": "Já existe um ativo com o ticker ALFA3"}
