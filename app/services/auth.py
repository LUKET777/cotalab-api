from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import settings
from app.errors import ErroDeNegocio
from app.models import Usuario
from app.repositories import usuario as repository

hasher = PasswordHasher()
# usado quando o e-mail não existe, para o tempo de resposta não denunciar isso
HASH_FALSO = hasher.hash("senha-que-ninguem-usa")


class EmailEmUso(ErroDeNegocio):
    mensagem = "Já existe uma conta com este e-mail"


class NaoAutenticado(ErroDeNegocio):
    status = 401
    mensagem = "Faça login para continuar"


class LoginInvalido(NaoAutenticado):
    mensagem = "E-mail ou senha incorretos"


def cadastrar(db: Session, email: str, senha: str) -> Usuario:
    if repository.buscar_por_email(db, email):
        raise EmailEmUso
    try:
        return repository.criar(db, Usuario(email=email, senha_hash=hasher.hash(senha)))
    except IntegrityError:
        db.rollback()
        raise EmailEmUso


def gerar_token(usuario_id: int) -> str:
    validade = datetime.now(timezone.utc) + timedelta(hours=settings.jwt_horas)
    return jwt.encode(
        {"sub": str(usuario_id), "exp": validade},
        settings.jwt_segredo,
        algorithm="HS256",
    )


def entrar(db: Session, email: str, senha: str) -> str:
    usuario = repository.buscar_por_email(db, email)
    try:
        hasher.verify(usuario.senha_hash if usuario else HASH_FALSO, senha)
    except VerificationError:
        raise LoginInvalido
    if usuario is None:
        raise LoginInvalido
    return gerar_token(usuario.id)


def usuario_do_token(db: Session, token: str) -> Usuario:
    try:
        dados = jwt.decode(
            token,
            settings.jwt_segredo,
            algorithms=["HS256"],
            options={"require": ["exp", "sub"]},
        )
        usuario = repository.buscar_por_id(db, int(dados["sub"]))
    except (jwt.InvalidTokenError, ValueError):
        raise NaoAutenticado
    if usuario is None:
        raise NaoAutenticado
    return usuario
