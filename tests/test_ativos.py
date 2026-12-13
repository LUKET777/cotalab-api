import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import get_db
from app.main import app
from app.models import Base

ALFA = {"ticker": "ALFA3", "nome": "Alfa", "tipo": "acao"}


@pytest.fixture
def cliente():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    def get_db_de_teste():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = get_db_de_teste
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()


def test_criar_ativo(cliente):
    resposta = cliente.post("/ativos", json=ALFA)

    assert resposta.status_code == 201
    assert resposta.json() == {**ALFA, "id": 1}


def test_criar_ativo_duplicado(cliente):
    cliente.post("/ativos", json=ALFA)

    resposta = cliente.post("/ativos", json=ALFA)

    assert resposta.status_code == 409
    assert resposta.json() == {"detail": "Já existe um ativo com o ticker ALFA3"}