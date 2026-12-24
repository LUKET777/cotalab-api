import jwt
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models import Usuario

CONTA = {"email": "Nova@Teste.dev", "senha": "uma-senha-boa"}


def test_cadastro_guarda_hash_e_login_funciona(cliente, banco):
    anonimo = TestClient(app)
    criado = anonimo.post("/auth/cadastro", json=CONTA)
    assert criado.status_code == 201
    with Session(banco) as db:
        guardado = db.get(Usuario, criado.json()["id"]).senha_hash
    assert guardado.startswith("$argon2")
    assert CONTA["senha"] not in guardado

    token = anonimo.post("/auth/login", json=CONTA).json()["access_token"]
    eu = anonimo.get("/auth/eu", headers={"Authorization": f"Bearer {token}"})
    assert eu.json()["email"] == "nova@teste.dev"


def test_email_repetido_e_senha_errada(cliente):
    cliente.post("/auth/cadastro", json=CONTA)
    assert cliente.post("/auth/cadastro", json=CONTA).status_code == 409
    errada = {**CONTA, "senha": "outra-senha-qualquer"}
    assert cliente.post("/auth/login", json=errada).status_code == 401
    ninguem = {"email": "x@teste.dev", "senha": "outra-senha-qualquer"}
    assert cliente.post("/auth/login", json=ninguem).status_code == 401


def test_sem_token_ou_com_token_falso(cliente):
    anonimo = TestClient(app)
    for rota in ["/fundos", "/ativos", "/ia/uso"]:
        assert anonimo.get(rota).status_code == 401
    falso = jwt.encode({"sub": "1", "exp": 9999999999}, "x" * 40, algorithm="HS256")
    resposta = anonimo.get("/fundos", headers={"Authorization": f"Bearer {falso}"})
    assert resposta.status_code == 401


def test_usuario_b_nao_acessa_o_fundo_do_usuario_a(outro):
    assert outro.get("/fundos").json() == []
    for rota in [
        "posicao?data=2026-12-11",
        "carteira",
        "cotas",
        "rentabilidade",
        "boletas",
        "movimentacoes",
    ]:
        assert outro.get(f"/fundos/1/{rota}").status_code == 404, rota
    outro.post("/ativos", json={"ticker": "ALFA3", "nome": "A", "tipo": "acao"})
    boleta = {
        "fundo_id": 1,
        "ativo_id": 1,
        "data": "2026-12-11",
        "tipo": "compra",
        "quantidade": "1",
        "preco": "1",
    }
    assert outro.post("/boletas", json=boleta).status_code == 404
    aplicacao = {"cotista": "B", "data": "2026-12-11", "tipo": "aplicacao", "valor": 1}
    assert outro.post("/fundos/1/movimentacoes", json=aplicacao).status_code == 404


def test_lote_grava_todas_ou_nenhuma(cliente):
    cliente.post("/ativos", json={"ticker": "ALFA3", "nome": "A", "tipo": "acao"})
    boleta = {
        "fundo_id": 1,
        "ativo_id": 1,
        "data": "2026-12-11",
        "tipo": "compra",
        "quantidade": "1",
        "preco": "1",
    }
    venda_demais = {**boleta, "tipo": "venda", "quantidade": "5"}

    resposta = cliente.post("/boletas/lote", json={"boletas": [boleta, venda_demais]})

    assert resposta.status_code == 409
    assert cliente.get("/fundos/1/boletas").json() == []
