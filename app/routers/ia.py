import json

import anthropic
from fastapi import APIRouter, Depends, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import ErroDeNegocio
from app.ia import assistente, nota
from app.ia.cliente import get_cliente_ia
from app.models import Usuario
from app.routers.deps import usuario_atual
from app.routers.documentacao import doc
from app.schemas.ia import NotaResponse, Pergunta
from app.services import fundo as fundo_service

router = APIRouter(tags=["IA"])

TAMANHO_MAXIMO = 5 * 1024 * 1024


class ArquivoInvalido(ErroDeNegocio):
    status = 422
    mensagem = "Envie um arquivo PDF"


class ArquivoGrande(ErroDeNegocio):
    status = 413
    mensagem = "O PDF deve ter no máximo 5 MB"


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


@router.post(
    "/notas",
    response_model=NotaResponse,
    **doc(
        "Ler nota de corretagem (PDF)",
        "A IA devolve as operações para revisão. Nada é gravado aqui.",
        {
            "data": "2026-12-10",
            "itens": [
                {
                    "tipo": "compra",
                    "ticker": "ALFA3",
                    "quantidade": "100",
                    "preco": "24.00",
                    "ativo_id": 1,
                }
            ],
        },
        (401, 413, 422, 502, 503),
    ),
)
def ler_nota(
    arquivo: UploadFile,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(usuario_atual),
    cliente: anthropic.Anthropic = Depends(get_cliente_ia),
):
    pdf = arquivo.file.read(TAMANHO_MAXIMO + 1)
    if len(pdf) > TAMANHO_MAXIMO:
        raise ArquivoGrande
    if not pdf.startswith(b"%PDF"):
        raise ArquivoInvalido
    return nota.extrair(db, cliente, pdf)
