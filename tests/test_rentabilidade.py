from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models import CdiDiario, CotaDiaria
from app.services.rentabilidade import acumular, variacao


def test_juros_compostos_e_nao_soma_simples():
    assert acumular([Decimal("1"), Decimal("1")]) == Decimal("2.0100")


def test_variacao():
    assert variacao(Decimal("100"), Decimal("110")) == 10


def test_periodos_contra_o_cdi(cliente, banco):
    with Session(banco) as db:
        for dia, cota in [
            (date(2025, 12, 1), "1.00"),
            (date(2026, 11, 30), "1.10"),
            (date(2026, 12, 10), "1.21"),
            (date(2026, 12, 11), "1.2342"),
        ]:
            db.add(CotaDiaria(fundo_id=1, data=dia, pl=100, valor_cota=Decimal(cota)))
        db.add(CdiDiario(data=date(2026, 12, 10), taxa=Decimal("1")))
        db.add(CdiDiario(data=date(2026, 12, 11), taxa=Decimal("1")))
        db.commit()

    r = cliente.get("/fundos/1/rentabilidade").json()

    assert Decimal(r["no_dia"]["fundo"]) == 2
    assert Decimal(r["no_dia"]["percentual_do_cdi"]) == 200
    assert Decimal(r["no_mes"]["fundo"]) == Decimal("12.2")
    assert Decimal(r["no_mes"]["cdi"]) == Decimal("2.01")
    assert r["doze_meses"]["inicio"] == "2025-12-01"
    assert Decimal(r["acumulado"]["fundo"]) == Decimal("23.42")
