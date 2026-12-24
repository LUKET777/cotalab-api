"""Mede os acertos do assistente com a API de verdade (gasta tokens).

python -m app.seed
python -m evals.rodar
"""

import json
from datetime import date
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import engine
from app.ia import assistente
from app.ia.cliente import get_cliente_ia
from app.models import Fundo, UsoIa
from app.repositories import usuario as usuario_repository
from app.seed import EMAIL


def main() -> None:
    perguntas = json.loads(Path(__file__).with_name("perguntas.json").read_text("utf-8"))
    cliente = get_cliente_ia()
    acertos = 0

    with Session(engine) as db:
        usuario = usuario_repository.buscar_por_email(db, EMAIL)
        if usuario is None:
            raise SystemExit("Rode antes: python -m app.seed")
        fundo = db.scalar(
            select(Fundo).where(
                Fundo.usuario_id == usuario.id, Fundo.nome == "Fundo Planilha"
            )
        )
        for caso in perguntas:
            # o eval não conta no limite diário: usa um registro próprio
            uso = UsoIa(
                usuario_id=usuario.id,
                dia=date(2000, 1, 1),
                recurso="eval",
                modelo=settings.ia_modelo,
                tokens_entrada=0,
                tokens_saida=0,
            )
            db.add(uso)
            db.commit()
            eventos = assistente.responder(
                db, cliente, uso, fundo.id, usuario.id, caso["pergunta"]
            )
            texto = "".join(e["texto"] for e in eventos if e["tipo"] == "texto").lower()
            certo = all(t.lower() in texto for t in caso["deve_conter"]) and not any(
                t.lower() in texto for t in caso.get("nao_deve_conter", [])
            )
            acertos += certo
            print(f"{'OK  ' if certo else 'ERRO'} {caso['pergunta']}")
            if not certo:
                print(f"     resposta: {texto[:400]}")

    print(f"\nAcertos: {acertos} de {len(perguntas)} ({settings.ia_modelo})")


if __name__ == "__main__":
    main()
