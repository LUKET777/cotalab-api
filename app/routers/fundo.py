from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Usuario
from app.routers.boleta import BOLETA
from app.routers.deps import usuario_atual
from app.routers.documentacao import doc
from app.schemas.boleta import BoletaResponse
from app.schemas.carteira import CarteiraResponse
from app.schemas.cota import CotaResponse
from app.schemas.fundo import FundoCreate, FundoResponse
from app.schemas.movimentacao import MovimentacaoCreate, MovimentacaoResponse
from app.schemas.posicao import PosicaoResponse
from app.schemas.rentabilidade import RentabilidadeResponse
from app.services import boleta as boleta_service
from app.services import fundo as service
from app.services import movimentacao as movimentacao_service
from app.services import rentabilidade as rentabilidade_service
from app.services.carteira import carteira_do_fundo
from app.services.posicao import posicao_do_fundo

router = APIRouter(prefix="/fundos", tags=["fundos"])

FUNDO = {"id": 1, "nome": "Fundo CotaLab"}
POSICAO = {"ativo_id": 1, "ticker": "ALFA3", "quantidade": "100", "preco_medio": "20"}
CARTEIRA = {
    "data": "2026-12-11",
    "itens": [
        {
            **POSICAO,
            "preco_atual": "25",
            "data_preco": "2026-12-11",
            "valor": "2500.00",
            "percentual_pl": "20.00",
        }
    ],
    "caixa": "10000.00",
    "pl": "12500.00",
}
COTA = {
    "data": "2026-12-11",
    "pl": "130000.00",
    "valor_cota": "1.08333333",
    "cdi_acumulado": "0.1801",
}
PERIODO = {
    "inicio": "2026-12-07",
    "fundo": "8.3333",
    "cdi": "0.1801",
    "percentual_do_cdi": "4627.0461",
}
RENTABILIDADE = {
    "data": "2026-12-11",
    "no_dia": PERIODO,
    "no_mes": PERIODO,
    "doze_meses": PERIODO,
    "acumulado": PERIODO,
}
MOVIMENTACAO = {
    "id": 1,
    "cotista": "Diego",
    "data": "2026-12-09",
    "tipo": "aplicacao",
    "valor": "21000.00",
    "quantidade_cotas": "20000",
}


@router.get(
    "",
    response_model=list[FundoResponse],
    **doc("Listar meus fundos", "Só os fundos do usuário logado.", [FUNDO], (401,)),
)
def listar(db: Session = Depends(get_db), usuario: Usuario = Depends(usuario_atual)):
    return service.listar(db, usuario.id)


@router.post(
    "",
    response_model=FundoResponse,
    **doc("Criar fundo", "O fundo nasce sem cotistas.", FUNDO, (401, 422), 201),
)
def criar(
    dados: FundoCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(usuario_atual),
):
    return service.criar(db, dados.nome, usuario.id)


@router.get(
    "/{fundo_id}/posicao",
    response_model=list[PosicaoResponse],
    **doc(
        "Posição numa data",
        "Quantidade e preço médio por ativo.",
        [POSICAO],
        (401, 404, 422),
    ),
)
def posicao(
    fundo_id: int,
    data: date,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(usuario_atual),
):
    return posicao_do_fundo(db, fundo_id, data, usuario.id)


@router.get(
    "/{fundo_id}/carteira",
    response_model=CarteiraResponse,
    **doc(
        "Carteira marcada a mercado",
        "Posição com preço atual, valor, % do PL, caixa e PL.",
        CARTEIRA,
        (401, 404, 422),
    ),
)
def carteira(
    fundo_id: int,
    data: date | None = None,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(usuario_atual),
):
    return carteira_do_fundo(db, fundo_id, data or date.today(), usuario.id)


@router.get(
    "/{fundo_id}/cotas",
    response_model=list[CotaResponse],
    **doc(
        "Histórico de cotas",
        "Cota e PL por dia, com o CDI acumulado desde o início do período.",
        [COTA],
        (401, 404, 422),
    ),
)
def cotas(
    fundo_id: int,
    inicio: date | None = None,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(usuario_atual),
):
    return rentabilidade_service.historico(db, fundo_id, usuario.id, inicio)


@router.get(
    "/{fundo_id}/rentabilidade",
    response_model=RentabilidadeResponse,
    **doc(
        "Rentabilidade contra o CDI",
        "Valores em %, acumulados por juros compostos.",
        RENTABILIDADE,
        (401, 404),
    ),
)
def rentabilidade(
    fundo_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(usuario_atual),
):
    return rentabilidade_service.rentabilidade(db, fundo_id, usuario.id)


@router.get(
    "/{fundo_id}/boletas",
    response_model=list[BoletaResponse],
    **doc("Listar boletas", "Da mais nova para a mais antiga.", [BOLETA], (401, 404)),
)
def boletas(
    fundo_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(usuario_atual),
):
    return boleta_service.listar(db, fundo_id, usuario.id)


@router.get(
    "/{fundo_id}/movimentacoes",
    response_model=list[MovimentacaoResponse],
    **doc("Listar aplicações e resgates", "Por data.", [MOVIMENTACAO], (401, 404)),
)
def movimentacoes(
    fundo_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(usuario_atual),
):
    return movimentacao_service.listar(db, fundo_id, usuario.id)


@router.post(
    "/{fundo_id}/movimentacoes",
    response_model=MovimentacaoResponse,
    **doc(
        "Registrar aplicação ou resgate",
        "Usa a cota do próprio dia: muda a quantidade de cotas, não o valor da cota.",
        MOVIMENTACAO,
        (401, 404, 409, 422),
        201,
    ),
)
def movimentar(
    fundo_id: int,
    dados: MovimentacaoCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(usuario_atual),
):
    return movimentacao_service.criar(db, fundo_id, dados, usuario.id)
