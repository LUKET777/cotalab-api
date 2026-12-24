import argparse
import logging
from datetime import date

from sqlalchemy.orm import Session

from app.clients.bcb import buscar_cdi
from app.database import engine
from app.services.cdi_diario import gravar_cdi

logger = logging.getLogger("importar_cdi")


def importar_cdi(db: Session, data: date) -> int:
    try:
        taxa = buscar_cdi(data)
        if taxa is None:
            logger.warning("Sem CDI em %s", data)
            return 0
        resultado = gravar_cdi(db, data, taxa)
        logger.info("CDI %s: %s (%s)", data, taxa, resultado)
        return 0
    except Exception as erro:
        db.rollback()
        logger.error("Falha na importação do CDI: %s", erro)
        return 1


def main() -> None:
    parser = argparse.ArgumentParser(description="Importa o CDI diário")
    parser.add_argument(
        "--data", required=True, type=date.fromisoformat, help="AAAA-MM-DD"
    )
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    with Session(engine) as db:
        erros = importar_cdi(db, args.data)

    raise SystemExit(erros)


if __name__ == "__main__":
    main()
