from datetime import date
from decimal import Decimal

import httpx

URL_CDI = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.12/dados"


def buscar_cdi(data: date) -> Decimal | None:
    dia = data.strftime("%d/%m/%Y")

    resposta = httpx.get(
        URL_CDI,
        params={"formato": "json", "dataInicial": dia, "dataFinal": dia},
        timeout=10,
    )
    if resposta.status_code == 404:
        return None
    resposta.raise_for_status()

    for item in resposta.json():
        if item["data"] == dia:
            return Decimal(item["valor"])

    return None
