"""Rentabilidade da cota contra o CDI, sempre por juros compostos."""

from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy.orm import Session

from app.repositories import cdi_diario as cdi_repository
from app.repositories import cota_diaria as cota_repository
from app.schemas.cota import CotaResponse
from app.schemas.rentabilidade import Periodo, RentabilidadeResponse
from app.services import fundo as fundo_service
from app.services.cota import arredondar

QUATRO_CASAS = Decimal("0.0001")
CEM = Decimal("100")


def variacao(inicial: Decimal, final: Decimal) -> Decimal:
    """Variação em %: de 100 para 110 = 10."""
    return (final / inicial - 1) * CEM


def acumular(taxas: list[Decimal]) -> Decimal:
    """Juros compostos: 1% e depois 1% dá 2,01%, e não 2%."""
    fator = Decimal("1")
    for taxa in taxas:
        fator *= 1 + taxa / CEM
    return (fator - 1) * CEM


def rentabilidade(db: Session, fundo_id: int, usuario_id: int) -> RentabilidadeResponse:
    fundo_service.buscar_do_usuario(db, fundo_id, usuario_id)
    cotas = cota_repository.listar(db, fundo_id)
    if not cotas:
        return RentabilidadeResponse(data=None)

    atual = cotas[-1]

    def periodo(base) -> Periodo | None:
        if base is None:
            return None
        fundo = variacao(base.valor_cota, atual.valor_cota)
        dias = cdi_repository.listar_entre(db, base.data, atual.data)
        cdi = acumular([d.taxa for d in dias]) if dias else None
        return Periodo(
            inicio=base.data,
            fundo=arredondar(fundo, QUATRO_CASAS),
            cdi=None if cdi is None else arredondar(cdi, QUATRO_CASAS),
            percentual_do_cdi=arredondar(fundo / cdi * CEM, QUATRO_CASAS)
            if cdi
            else None,
        )

    def base_ate(limite: date):
        """Última cota até `limite`; se o fundo é mais novo, a primeira de todas."""
        anteriores = [c for c in cotas[:-1] if c.data <= limite]
        if anteriores:
            return anteriores[-1]
        return cotas[0] if len(cotas) > 1 else None

    return RentabilidadeResponse(
        data=atual.data,
        no_dia=periodo(cotas[-2] if len(cotas) > 1 else None),
        no_mes=periodo(base_ate(atual.data.replace(day=1) - timedelta(days=1))),
        doze_meses=periodo(base_ate(atual.data - timedelta(days=365))),
        acumulado=periodo(cotas[0] if len(cotas) > 1 else None),
    )


def historico(
    db: Session, fundo_id: int, usuario_id: int, inicio: date | None = None
) -> list[CotaResponse]:
    """Série da cota com o CDI acumulado desde o primeiro dia do período."""
    fundo_service.buscar_do_usuario(db, fundo_id, usuario_id)
    cotas = cota_repository.listar(db, fundo_id, inicio)
    if not cotas:
        return []
    taxas = cdi_repository.listar_entre(db, cotas[0].data, cotas[-1].data)

    serie = []
    fator = Decimal("1")
    i = 0
    for c in cotas:
        while i < len(taxas) and taxas[i].data <= c.data:
            fator *= 1 + taxas[i].taxa / CEM
            i += 1
        item = CotaResponse.model_validate(c)
        item.cdi_acumulado = arredondar((fator - 1) * CEM, QUATRO_CASAS)
        serie.append(item)
    return serie
