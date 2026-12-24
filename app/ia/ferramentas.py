"""Ferramentas que o assistente pode chamar.

O fundo e o usuário são fixados pelo servidor: o modelo só escolhe datas,
então não consegue ler o fundo de outra pessoa.
"""

import json
from datetime import date

from sqlalchemy.orm import Session

from app.services import boleta as boleta_service
from app.services import movimentacao as movimentacao_service
from app.services import rentabilidade as rentabilidade_service
from app.services.carteira import carteira_do_fundo


def _esquema(campos: dict) -> dict:
    return {"type": "object", "properties": campos, "additionalProperties": False}


DATA = {"type": "string", "description": "Data no formato AAAA-MM-DD"}

FERRAMENTAS = [
    {
        "name": "carteira",
        "description": "Ativos, preços, valor, % do PL, caixa e PL do fundo numa data.",
        "input_schema": _esquema({"data": DATA}),
    },
    {
        "name": "historico_cotas",
        "description": "Cota, PL e CDI acumulado de cada dia do fundo.",
        "input_schema": _esquema({"inicio": DATA}),
    },
    {
        "name": "rentabilidade",
        "description": "Rentabilidade no dia, no mês, em 12 meses e acumulada, e o CDI.",
        "input_schema": _esquema({}),
    },
    {
        "name": "boletas",
        "description": "Compras e vendas de ativos lançadas no fundo.",
        "input_schema": _esquema({}),
    },
    {
        "name": "aplicacoes_e_resgates",
        "description": "Aplicações e resgates dos cotistas, com as cotas de cada um.",
        "input_schema": _esquema({}),
    },
]

ROTULOS = {
    "carteira": "posição",
    "historico_cotas": "histórico de cotas",
    "rentabilidade": "rentabilidade",
    "boletas": "boletas",
    "aplicacoes_e_resgates": "aplicações e resgates",
}


def executar(
    db: Session, fundo_id: int, usuario_id: int, nome: str, entrada: dict
) -> str:
    def data_de(campo: str) -> date | None:
        valor = entrada.get(campo)
        return date.fromisoformat(valor) if valor else None

    if nome == "carteira":
        dia = data_de("data") or date.today()
        return carteira_do_fundo(db, fundo_id, dia, usuario_id).model_dump_json()
    if nome == "rentabilidade":
        return rentabilidade_service.rentabilidade(
            db, fundo_id, usuario_id
        ).model_dump_json()
    if nome == "historico_cotas":
        serie = rentabilidade_service.historico(
            db, fundo_id, usuario_id, data_de("inicio")
        )
        return json.dumps([c.model_dump(mode="json") for c in serie[-260:]])
    if nome == "boletas":
        return json.dumps(
            [
                {
                    "data": str(b.data),
                    "tipo": b.tipo,
                    "ativo_id": b.ativo_id,
                    "quantidade": str(b.quantidade),
                    "preco": str(b.preco),
                }
                for b in boleta_service.listar(db, fundo_id, usuario_id)[:200]
            ]
        )
    if nome == "aplicacoes_e_resgates":
        return json.dumps(
            [
                {
                    "data": str(m.data),
                    "tipo": m.tipo,
                    "cotista": m.cotista,
                    "valor": str(m.valor),
                    "cotas": str(m.quantidade_cotas),
                }
                for m in movimentacao_service.listar(db, fundo_id, usuario_id)[-200:]
            ]
        )
    raise ValueError(f"ferramenta desconhecida: {nome}")
