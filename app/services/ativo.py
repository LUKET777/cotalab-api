from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Ativo
from app.repositories import ativo as repository
from app.schemas.ativo import AtivoCreate, AtivoUpdate


class TickerDuplicado(Exception):
    pass


class AtivoNaoEncontrado(Exception):
    pass


class AtivoEmUso(Exception):
    pass


def listar_ativos(db: Session) -> list[Ativo]:
    return repository.listar(db)


def buscar_ativo(db: Session, ativo_id: int) -> Ativo:
    ativo = repository.buscar_por_id(db, ativo_id)
    if ativo is None:
        raise AtivoNaoEncontrado
    return ativo


def criar_ativo(db: Session, dados: AtivoCreate) -> Ativo:
    if repository.buscar_por_ticker(db, dados.ticker):
        raise TickerDuplicado
    return repository.criar(db, Ativo(**dados.model_dump()))


def alterar_ativo(db: Session, ativo_id: int, dados: AtivoUpdate) -> Ativo:
    ativo = buscar_ativo(db, ativo_id)
    mudancas = dados.model_dump(exclude_none=True)
    if "ticker" in mudancas:
        outro = repository.buscar_por_ticker(db, mudancas["ticker"])
        if outro and outro.id != ativo.id:
            raise TickerDuplicado
    for campo, valor in mudancas.items():
        setattr(ativo, campo, valor)
    return repository.salvar(db, ativo)


def excluir_ativo(db: Session, ativo_id: int) -> None:
    ativo = buscar_ativo(db, ativo_id)
    try:
        repository.excluir(db, ativo)
    except IntegrityError:
        db.rollback()
        raise AtivoEmUso
