import json

import anthropic
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.ia import assistente
from app.ia.cliente import get_cliente_ia
from app.models import Usuario
from app.routers.deps import usuario_atual
from app.routers.documentacao import doc
from app.schemas.ia import Pergunta
from app.services import fundo as fundo_service

router = APIRouter(tags=["IA"])


@router.post(
    "/fundos/{fundo_id}/assistente",
    response_class=StreamingResponse,
    **doc(
        "Perguntar ao assistente",
        "Resposta em streaming (Server-Sent Events). Eventos: ferramenta, texto, "
        "erro e fim (com os dados consultados).",
        erros=(401, 404, 422, 503),
    ),
)
def perguntar(
    fundo_id: int,
    dados: Pergunta,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(usuario_atual),
    cliente: anthropic.Anthropic = Depends(get_cliente_ia),
):
    fundo_service.buscar_do_usuario(db, fundo_id, usuario.id)
    usuario_id = usuario.id
    banco = db.get_bind()

    def eventos():
        # sessão própria: o streaming continua depois que a rota termina
        with Session(banco) as sessao:
            for evento in assistente.responder(
                sessao,
                cliente,
                fundo_id,
                usuario_id,
                dados.pergunta,
            ):
                yield f"data: {json.dumps(evento, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        eventos(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
