from decimal import Decimal

from sqlalchemy.orm import Session

from app.repositories import cota_diaria
from app.seed import popular


def test_seed_reproduz_a_planilha_e_nao_duplica(banco):
    with Session(banco) as db:
        assert popular(db, "senha-de-teste") is True
        assert popular(db, "senha-de-teste") is False
        planilha = cota_diaria.listar(db, 2)
        demo = cota_diaria.listar(db, 3)

    assert planilha[-1].valor_cota == Decimal("1.08333333")
    assert len(demo) > 250
