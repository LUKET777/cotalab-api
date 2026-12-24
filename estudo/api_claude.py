"""Estudo da API do Claude (PP-39), separado do projeto.

    python estudo/api_claude.py mensagem|ferramenta|estruturado|streaming

Precisa de ANTHROPIC_API_KEY no ambiente. Cada exemplo gasta poucos tokens.
"""

import sys

from anthropic import Anthropic
from pydantic import BaseModel

MODELO = "claude-haiku-5-5"


def custo(resposta) -> None:
    uso = resposta.usage
    print(f"\n[tokens: {uso.input_tokens} de entrada, {uso.output_tokens} de saída]")


def mensagem(client: Anthropic) -> None:
    r = client.messages.create(
        model=MODELO,
        max_tokens=1024,
        system="Responda em uma frase, em português.",
        messages=[{"role": "user", "content": "O que é a cota de um fundo?"}],
    )
    print("".join(b.text for b in r.content if b.type == "text"))
    custo(r)


def ferramenta(client: Anthropic) -> None:
    ferramentas = [
        {
            "name": "cota_do_dia",
            "description": "Valor da cota numa data",
            "input_schema": {
                "type": "object",
                "properties": {"data": {"type": "string"}},
                "required": ["data"],
            },
        }
    ]
    historico = [{"role": "user", "content": "Qual era a cota em 2026-12-11?"}]
    r = client.messages.create(
        model=MODELO, max_tokens=1024, tools=ferramentas, messages=historico
    )
    pedido = next(b for b in r.content if b.type == "tool_use")
    print("O modelo pediu:", pedido.name, pedido.input)

    # quem executa a função é o SEU código; o modelo só pede
    historico.append({"role": "assistant", "content": r.content})
    historico.append(
        {
            "role": "user",
            "content": [
                {"type": "tool_result", "tool_use_id": pedido.id, "content": "1.0833"}
            ],
        }
    )
    r = client.messages.create(
        model=MODELO, max_tokens=1024, tools=ferramentas, messages=historico
    )
    print("".join(b.text for b in r.content if b.type == "text"))
    custo(r)


class Operacao(BaseModel):
    tipo: str
    ticker: str
    quantidade: int


def estruturado(client: Anthropic) -> None:
    r = client.messages.parse(
        model=MODELO,
        max_tokens=1024,
        output_format=Operacao,
        messages=[{"role": "user", "content": "Comprei 100 ações da ALFA3 hoje."}],
    )
    print(r.parsed_output)
    custo(r)


def streaming(client: Anthropic) -> None:
    with client.messages.stream(
        model=MODELO,
        max_tokens=1024,
        messages=[{"role": "user", "content": "Explique PL em três frases."}],
    ) as stream:
        for pedaco in stream.text_stream:
            print(pedaco, end="", flush=True)
        custo(stream.get_final_message())


EXEMPLOS = {f.__name__: f for f in (mensagem, ferramenta, estruturado, streaming)}

if __name__ == "__main__":
    nome = sys.argv[1] if len(sys.argv) > 1 else ""
    if nome not in EXEMPLOS:
        raise SystemExit(f"Use um destes: {', '.join(EXEMPLOS)}")
    EXEMPLOS[nome](Anthropic())
