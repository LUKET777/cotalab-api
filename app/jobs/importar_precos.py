import argparse
import logging
from datetime import date

from sqlalchemy.orm import Session

from app.clients.brapi import buscar_fechamento
from app.database import engine
from app.repositories import ativo as ativo_repository
from app.services.preco_diario import gravar_preco

logger = logging.getLogger("importar_precos")


def importar_precos(db: Session, data: date) -> int:
    ativos = [(a.id, a.ticker) for a in ativo_repository.listar(db) if a.tipo == "acao"]
    erros = 0

    for ativo_id, ticker in ativos:
        try:
            preco = buscar_fechamento(ticker, data)
            if preco is None:
                logger.warning("%s: sem preço em %s", ticker, data)
                continue
            resultado = gravar_preco(db, ativo_id, data, preco)
            logger.info("%s: %s (%s)", ticker, preco, resultado)
        except Exception as erro:
            db.rollback()
            erros += 1
            logger.error("%s: falha na importação: %s", ticker, erro)

    logger.info("Fim: %s ativos, %s com erro", len(ativos), erros)
    return erros


def main() -> None:
    parser = argparse.ArgumentParser(description="Importa preços de fechamento")
    parser.add_argument(
        "--data", required=True, type=date.fromisoformat, help="AAAA-MM-DD"
    )
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    with Session(engine) as db:
        erros = importar_precos(db, args.data)

    raise SystemExit(1 if erros else 0)


if __name__ == "__main__":
    main()
