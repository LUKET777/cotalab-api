from sqlalchemy.orm import Session

from app.errors import NaoEncontrado
from app.models import Fundo
from app.repositories import fundo as repository


class FundoNaoEncontrado(NaoEncontrado):
    mensagem = "Fundo não encontrado"


def buscar_do_usuario(
    db: Session, fundo_id: int, usuario_id: int, travar: bool = False
) -> Fundo:
    buscar = repository.travar if travar else repository.buscar_por_id
    fundo = buscar(db, fundo_id)
    # o fundo de outra pessoa responde 404, para não revelar que ele existe
    if fundo is None or fundo.usuario_id != usuario_id:
        raise FundoNaoEncontrado
    return fundo


def listar(db: Session, usuario_id: int) -> list[Fundo]:
    return repository.listar_do_usuario(db, usuario_id)


def criar(db: Session, nome: str, usuario_id: int) -> Fundo:
    fundo = Fundo(nome=nome, usuario_id=usuario_id)
    repository.adicionar(db, fundo)
    db.commit()
    db.refresh(fundo)
    return fundo
