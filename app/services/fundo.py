from sqlalchemy.orm import Session

from app.errors import NaoEncontrado
from app.models import Fundo
from app.repositories import fundo as repository


class FundoNaoEncontrado(NaoEncontrado):
    mensagem = "Fundo não encontrado"


def buscar(db: Session, fundo_id: int, travar: bool = False) -> Fundo:
    procurar = repository.travar if travar else repository.buscar_por_id
    fundo = procurar(db, fundo_id)
    if fundo is None:
        raise FundoNaoEncontrado
    return fundo
