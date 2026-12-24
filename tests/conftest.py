import os

# valores só de teste, para rodar sem arquivo .env (no CI, por exemplo)
os.environ.setdefault("POSTGRES_USER", "teste")
os.environ.setdefault("POSTGRES_PASSWORD", "teste")
os.environ.setdefault("POSTGRES_DB", "teste")
os.environ.setdefault("JWT_SEGREDO", "segredo-apenas-para-os-testes-000000")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app.database import get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Base, Fundo, Usuario  # noqa: E402
from app.services.auth import gerar_token  # noqa: E402


@pytest.fixture
def banco():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(Usuario(id=1, email="a@teste.dev", senha_hash="x"))
        session.add(Usuario(id=2, email="b@teste.dev", senha_hash="x"))
        session.flush()
        session.add(Fundo(nome="Fundo de Teste", usuario_id=1))
        session.commit()
    yield engine
    engine.dispose()


@pytest.fixture
def cliente(banco):
    """Cliente já logado como o usuário 1, dono do fundo 1."""

    def get_db_de_teste():
        with Session(banco) as session:
            yield session

    app.dependency_overrides[get_db] = get_db_de_teste
    yield TestClient(app, headers={"Authorization": f"Bearer {gerar_token(1)}"})
    app.dependency_overrides.clear()


@pytest.fixture
def outro(cliente):
    """Cliente logado como o usuário 2, que não tem nenhum fundo."""
    return TestClient(app, headers={"Authorization": f"Bearer {gerar_token(2)}"})
