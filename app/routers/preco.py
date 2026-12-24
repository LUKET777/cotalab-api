from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import NaoEncontrado
from app.routers.deps import usuario_atual
from app.routers.documentacao import doc
from app.schemas.preco import PrecoCreate
from app.services.ativo import AtivoNaoEncontrado, buscar_ativo
from app.services.preco_diario import gravar_preco

router = APIRouter(
    prefix="/precos", tags=["preços"], dependencies=[Depends(usuario_atual)]
)


@router.put(
    "",
    **doc(
        "Informar preço manualmente",
        "Para títulos, CDB e dias fora da brapi. Recalcula as cotas a partir da data.",
        {"resultado": "criado"},
        (401, 404, 409, 422),
    ),
)
def gravar(dados: PrecoCreate, db: Session = Depends(get_db)) -> dict[str, str]:
    try:
        buscar_ativo(db, dados.ativo_id)
    except AtivoNaoEncontrado:
        raise NaoEncontrado("Ativo não encontrado")
    return {"resultado": gravar_preco(db, dados.ativo_id, dados.data, dados.preco)}
