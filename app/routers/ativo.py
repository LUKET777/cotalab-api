from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.routers.deps import usuario_atual
from app.routers.documentacao import doc
from app.schemas.ativo import AtivoCreate, AtivoResponse, AtivoUpdate
from app.services import ativo as service

router = APIRouter(
    prefix="/ativos", tags=["ativos"], dependencies=[Depends(usuario_atual)]
)

NAO_ENCONTRADO = "Ativo não encontrado"
ATIVO = {"id": 1, "ticker": "ALFA3", "nome": "Alfa", "tipo": "acao"}


@router.get(
    "",
    response_model=list[AtivoResponse],
    **doc("Listar ativos", "Todos os ativos cadastrados.", [ATIVO], (401,)),
)
def listar(db: Session = Depends(get_db)):
    return service.listar_ativos(db)


@router.get(
    "/{ativo_id}",
    response_model=AtivoResponse,
    **doc("Buscar ativo", "Um ativo pelo id.", ATIVO, (401, 404)),
)
def buscar(ativo_id: int, db: Session = Depends(get_db)):
    try:
        return service.buscar_ativo(db, ativo_id)
    except service.AtivoNaoEncontrado:
        raise HTTPException(status_code=404, detail=NAO_ENCONTRADO)


@router.post(
    "",
    response_model=AtivoResponse,
    **doc("Cadastrar ativo", "O ticker é único.", ATIVO, (401, 409, 422), 201),
)
def criar(dados: AtivoCreate, db: Session = Depends(get_db)):
    try:
        return service.criar_ativo(db, dados)
    except service.TickerDuplicado:
        raise HTTPException(
            status_code=409,
            detail=f"Já existe um ativo com o ticker {dados.ticker}",
        )


@router.patch(
    "/{ativo_id}",
    response_model=AtivoResponse,
    **doc("Alterar ativo", "Só os campos enviados mudam.", ATIVO, (401, 404, 409, 422)),
)
def alterar(ativo_id: int, dados: AtivoUpdate, db: Session = Depends(get_db)):
    try:
        return service.alterar_ativo(db, ativo_id, dados)
    except service.AtivoNaoEncontrado:
        raise HTTPException(status_code=404, detail=NAO_ENCONTRADO)
    except service.TickerDuplicado:
        raise HTTPException(
            status_code=409,
            detail=f"Já existe um ativo com o ticker {dados.ticker}",
        )


@router.delete(
    "/{ativo_id}",
    **doc(
        "Excluir ativo",
        "Só exclui ativo sem boletas nem preços. Sem corpo na resposta (204).",
        erros=(401, 404, 409),
        status=204,
    ),
)
def excluir(ativo_id: int, db: Session = Depends(get_db)):
    try:
        service.excluir_ativo(db, ativo_id)
    except service.AtivoNaoEncontrado:
        raise HTTPException(status_code=404, detail=NAO_ENCONTRADO)
    except service.AtivoEmUso:
        raise HTTPException(
            status_code=409,
            detail="Este ativo tem boletas ou preços e não pode ser excluído",
        )
