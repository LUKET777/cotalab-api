from datetime import date, datetime, timezone
from decimal import Decimal

import httpx

from app.config import settings

URL_BASE = "https://brapi.dev/api/quote"


def buscar_fechamento(ticker: str, data: date) -> Decimal | None:
    headers = {}
    if settings.brapi_token:
        headers = {"Authorization": f"Bearer {settings.brapi_token}"}

    resposta = httpx.get(
        f"{URL_BASE}/{ticker}",
        params={"range": "3mo", "interval": "1d"},
        headers=headers,
        timeout=10,
    )
    resposta.raise_for_status()

    historico = resposta.json()["results"][0]["historicalDataPrice"]
    for item in historico:
        data_item = datetime.fromtimestamp(item["date"], tz=timezone.utc).date()
        if data_item == data and item["close"] is not None:
            return Decimal(str(item["close"]))

    return None
