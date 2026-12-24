from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.jobs import importar_precos as job
from app.models import Ativo, Base, PrecoDiario

DIA = date(2026, 12, 11)


@pytest.fixture
def db():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(Ativo(ticker="FALHA3", nome="Falha", tipo="acao"))
        session.add(Ativo(ticker="BOA3", nome="Boa", tipo="acao"))
        session.commit()
        yield session
    engine.dispose()


def api_falsa(ticker, data):
    if ticker == "FALHA3":
        raise RuntimeError("API fora do ar")
    return Decimal("10.50")


def precos_gravados(db):
    return list(db.scalars(select(PrecoDiario)))


def test_grava_o_preco_da_data_informada(db, monkeypatch):
    monkeypatch.setattr(job, "buscar_fechamento", api_falsa)

    job.importar_precos(db, DIA)

    [registro] = precos_gravados(db)
    assert registro.data == DIA
    assert registro.preco == Decimal("10.50")


def test_rodar_duas_vezes_nao_duplica(db, monkeypatch):
    monkeypatch.setattr(job, "buscar_fechamento", api_falsa)

    job.importar_precos(db, DIA)
    job.importar_precos(db, DIA)

    assert len(precos_gravados(db)) == 1


def test_falha_em_um_ativo_registra_e_segue(db, monkeypatch, caplog):
    monkeypatch.setattr(job, "buscar_fechamento", api_falsa)

    erros = job.importar_precos(db, DIA)

    assert erros == 1
    assert "FALHA3" in caplog.text
    assert len(precos_gravados(db)) == 1
