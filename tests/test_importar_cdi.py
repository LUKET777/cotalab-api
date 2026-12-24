from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.jobs import importar_cdi as job
from app.models import Base, CdiDiario

DIA = date(2026, 12, 11)


@pytest.fixture
def db():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


def api_falsa(data):
    return Decimal("0.050788")


def api_sem_cdi(data):
    return None


def api_fora_do_ar(data):
    raise RuntimeError("API fora do ar")


def taxas_gravadas(db):
    return list(db.scalars(select(CdiDiario)))


def test_grava_a_taxa_da_data_informada(db, monkeypatch):
    monkeypatch.setattr(job, "buscar_cdi", api_falsa)

    job.importar_cdi(db, DIA)

    [registro] = taxas_gravadas(db)
    assert registro.data == DIA
    assert registro.taxa == Decimal("0.050788")


def test_rodar_duas_vezes_nao_duplica(db, monkeypatch):
    monkeypatch.setattr(job, "buscar_cdi", api_falsa)

    job.importar_cdi(db, DIA)
    job.importar_cdi(db, DIA)

    assert len(taxas_gravadas(db)) == 1


def test_dia_sem_cdi_nao_grava_nem_da_erro(db, monkeypatch):
    monkeypatch.setattr(job, "buscar_cdi", api_sem_cdi)

    erros = job.importar_cdi(db, DIA)

    assert erros == 0
    assert taxas_gravadas(db) == []


def test_falha_na_api_registra_o_erro(db, monkeypatch, caplog):
    monkeypatch.setattr(job, "buscar_cdi", api_fora_do_ar)

    erros = job.importar_cdi(db, DIA)

    assert erros == 1
    assert "API fora do ar" in caplog.text
    assert taxas_gravadas(db) == []
