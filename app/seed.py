"""Dados fictícios de demonstração:  python -m app.seed

Cria o usuário demo com dois fundos:
  - "Fundo Planilha": os 5 dias do estudo de domínio (PP-7)
  - "Fundo Demonstração": um ano de histórico, para o gráfico
Rodar de novo não duplica nada.
"""

import math
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy.orm import Session

from app.config import settings
from app.database import engine
from app.models import (
    Ativo,
    Boleta,
    CdiDiario,
    Fundo,
    MovimentacaoCotista,
    PrecoDiario,
    Usuario,
)
from app.repositories import usuario as usuario_repository
from app.services import cota
from app.services.auth import hasher

EMAIL = "demo@cotalab.dev"
FIM = date(2026, 12, 11)
CDI_DIARIO = Decimal("0.045")  # % ao dia, valor fictício
DIAS_PLANILHA = [date(2026, 12, d) for d in (7, 8, 9, 10, 11)]

PLANILHA = {  # ticker: (nome, tipo, quantidade, preços dos 5 dias)
    "ALFA3": ("Alfa (fictícia)", "acao", 1000, [20, 22, 24, 26, 25]),
    "BETA4": ("Beta (fictícia)", "acao", 500, [60, 58, 62, 70, 68]),
    "GAMA": ("CDB Gama (fictício)", "cdb", 40, [1000] * 5),
}
DEMO = {  # ticker: (nome, tipo, quantidade, preço inicial, alta no ano, balanço)
    "DELT3": ("Delta (fictícia)", "acao", 8000, 25, 0.22, 0.05),
    "EPSI4": ("Épsilon (fictícia)", "acao", 3000, 60, 0.12, 0.05),
    "TITU27": ("Título público fictício", "titulo_publico", 500, 900, 0.14, 0.0),
}


def dias_uteis(inicio: date, fim: date) -> list[date]:
    dias = (inicio + timedelta(d) for d in range((fim - inicio).days + 1))
    return [d for d in dias if d.weekday() < 5]


def criar_ativo(db: Session, ticker: str, nome: str, tipo: str) -> Ativo:
    ativo = Ativo(ticker=ticker, nome=nome, tipo=tipo)
    db.add(ativo)
    db.flush()
    return ativo


def aplicar(db: Session, fundo: Fundo, cotista: str, dia: date, valor: int) -> None:
    db.add(
        MovimentacaoCotista(
            fundo_id=fundo.id,
            cotista=cotista,
            data=dia,
            tipo="aplicacao",
            valor=Decimal(valor),
        )
    )


def comprar(db, fundo, ativo, dia, quantidade, preco) -> None:
    db.add(
        Boleta(
            fundo_id=fundo.id,
            ativo_id=ativo.id,
            data=dia,
            tipo="compra",
            quantidade=Decimal(quantidade),
            preco=Decimal(preco),
        )
    )


def popular(db: Session, senha: str) -> bool:
    if usuario_repository.buscar_por_email(db, EMAIL):
        return False

    usuario = Usuario(email=EMAIL, senha_hash=hasher.hash(senha))
    db.add(usuario)
    db.flush()
    planilha = Fundo(nome="Fundo Planilha", usuario_id=usuario.id)
    demo = Fundo(nome="Fundo Demonstração", usuario_id=usuario.id)
    db.add_all([planilha, demo])
    db.flush()

    aplicar(db, planilha, "Ana", DIAS_PLANILHA[0], 100000)
    aplicar(db, planilha, "Diego", DIAS_PLANILHA[2], 21000)
    for ticker, (nome, tipo, quantidade, precos) in PLANILHA.items():
        ativo = criar_ativo(db, ticker, nome, tipo)
        for dia, preco in zip(DIAS_PLANILHA, precos):
            db.add(PrecoDiario(ativo_id=ativo.id, data=dia, preco=Decimal(preco)))
        comprar(db, planilha, ativo, DIAS_PLANILHA[0], quantidade, precos[0])

    dias = dias_uteis(FIM - timedelta(days=370), FIM)
    aplicar(db, demo, "Bruna", dias[0], 700000)
    aplicar(db, demo, "Carlos", dias[120], 150000)
    for n, (ticker, dados) in enumerate(DEMO.items()):
        nome, tipo, quantidade, inicial, alta, balanco = dados
        ativo = criar_ativo(db, ticker, nome, tipo)
        for i, dia in enumerate(dias):
            fator = 1 + alta * i / len(dias) + balanco * math.sin(i / (9 + n * 4))
            preco = Decimal(f"{inicial * fator:.2f}")
            db.add(PrecoDiario(ativo_id=ativo.id, data=dia, preco=preco))
            if i == 0:
                comprar(db, demo, ativo, dia, quantidade, preco)

    for dia in dias_uteis(dias[0], FIM):
        db.add(CdiDiario(data=dia, taxa=CDI_DIARIO))
    db.flush()

    for fundo in (planilha, demo):
        cota.recalcular(db, fundo.id)
    db.commit()
    return True


def main() -> None:
    senha = settings.demo_senha
    if not senha or len(senha) < 8:
        raise SystemExit("Defina DEMO_SENHA (8 caracteres ou mais) no .env")
    with Session(engine) as db:
        criado = popular(db, senha)
    print(f"Dados criados. Login: {EMAIL}" if criado else "Os dados já existiam.")


if __name__ == "__main__":
    main()
