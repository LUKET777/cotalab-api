from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.repositories import boleta as boleta_repository
from app.repositories import preco_diario as preco_repository
from app.schemas.carteira import CarteiraResponse, ItemCarteira
from app.services import cota
from app.services.posicao import posicao_do_fundo


def carteira_do_fundo(
    db: Session, fundo_id: int, data: date, usuario_id: int
) -> CarteiraResponse:
    """Posição marcada a mercado: valor de cada ativo, caixa, PL e % do PL."""
    posicoes = posicao_do_fundo(db, fundo_id, data, usuario_id)
    ids = [p.ativo_id for p in posicoes]

    precos: dict[int, tuple[Decimal, date]] = {}
    boletas = boleta_repository.listar_do_fundo_ate(db, fundo_id, data)
    for b in sorted(boletas, key=lambda b: (b.data, b.id)):
        precos.setdefault(b.ativo_id, (b.preco, b.data))
    for p in preco_repository.listar_dos_ativos(db, ids) if ids else []:
        if p.data <= data:
            precos[p.ativo_id] = (p.preco, p.data)

    caixa, _ = cota.caixa_e_cotas(db, fundo_id, data)
    valores = {p.ativo_id: p.quantidade * precos[p.ativo_id][0] for p in posicoes}
    pl = sum(valores.values(), Decimal("0")) + caixa

    itens = [
        ItemCarteira(
            ativo_id=p.ativo_id,
            ticker=p.ticker,
            quantidade=p.quantidade,
            preco_medio=p.preco_medio,
            preco_atual=precos[p.ativo_id][0],
            data_preco=precos[p.ativo_id][1],
            valor=cota.arredondar(valores[p.ativo_id], cota.CENTAVOS),
            percentual_pl=cota.arredondar(valores[p.ativo_id] / pl * 100, cota.CENTAVOS)
            if pl
            else Decimal("0"),
        )
        for p in posicoes
    ]
    return CarteiraResponse(
        data=data,
        itens=itens,
        caixa=cota.arredondar(caixa, cota.CENTAVOS),
        pl=cota.arredondar(pl, cota.CENTAVOS),
    )
