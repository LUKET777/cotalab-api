from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Usuario
from app.routers.deps import usuario_atual
from app.routers.documentacao import doc
from app.schemas.auth import Credenciais, TokenResponse, UsuarioResponse
from app.services import auth as service

router = APIRouter(prefix="/auth", tags=["login"])
USUARIO = {"id": 1, "email": "demo@cotalab.dev"}


@router.post(
    "/cadastro",
    response_model=UsuarioResponse,
    **doc("Criar conta", "A senha é guardada com hash argon2.", USUARIO, (409, 422), 201),
)
def cadastrar(dados: Credenciais, db: Session = Depends(get_db)):
    return service.cadastrar(db, dados.email, dados.senha)


@router.post(
    "/login",
    response_model=TokenResponse,
    **doc(
        "Entrar",
        "Devolve um token JWT para o cabeçalho Authorization: Bearer.",
        {"access_token": "eyJhbGciOi...", "token_type": "bearer"},
        (401, 422),
    ),
)
def entrar(dados: Credenciais, db: Session = Depends(get_db)):
    return TokenResponse(access_token=service.entrar(db, dados.email, dados.senha))


@router.get(
    "/eu",
    response_model=UsuarioResponse,
    **doc("Quem sou eu", "Usuário dono do token.", USUARIO, (401,)),
)
def eu(usuario: Usuario = Depends(usuario_atual)):
    return usuario
