"""IA testada com um cliente falso: nenhum teste chama a API de verdade."""

import json
from types import SimpleNamespace as N

import anthropic
import httpx
import pytest

from app.config import settings
from app.ia.cliente import get_cliente_ia
from app.main import app
from app.schemas.ia import NotaExtraida

USO = N(input_tokens=1000, output_tokens=100)


class Stream:
    def __init__(self, textos, resposta):
        self.text_stream = textos
        self.resposta = resposta

    def __enter__(self):
        return self

    def __exit__(self, *erro):
        return False

    def get_final_message(self):
        return self.resposta


class Falso:
    def __init__(self, rodadas=(), nota=None, erro=None):
        self.rodadas = list(rodadas)
        self.nota = nota
        self.erro = erro
        self.pedidos = []
        self.messages = self

    def stream(self, **pedido):
        if self.erro:
            raise self.erro
        self.pedidos.append(pedido)
        return self.rodadas.pop(0)

    def parse(self, **pedido):
        return N(parsed_output=self.nota, usage=USO)


def usar(falso):
    app.dependency_overrides[get_cliente_ia] = lambda: falso
    return falso


def eventos(resposta):
    return [json.loads(x[6:]) for x in resposta.text.split("\n\n") if x]


def rodada_com_ferramenta():
    bloco = N(type="tool_use", id="t1", name="rentabilidade", input={})
    return Stream([], N(stop_reason="tool_use", content=[bloco], usage=USO))


def rodada_final():
    return Stream(["A cota ", "subiu."], N(stop_reason="end_turn", usage=USO))


def perguntar(cliente):
    return cliente.post("/fundos/1/assistente", json={"pergunta": "Por que mudou?"})


def test_usa_ferramenta_faz_streaming_e_registra_custo(cliente):
    falso = usar(Falso([rodada_com_ferramenta(), rodada_final()]))

    recebidos = eventos(perguntar(cliente))

    assert [e["tipo"] for e in recebidos] == ["ferramenta", "texto", "texto", "fim"]
    assert recebidos[0]["nome"] == "rentabilidade"
    assert recebidos[-1]["consultas"][0]["ferramenta"] == "rentabilidade"
    devolvido = falso.pedidos[1]["messages"][-1]["content"][0]
    assert devolvido["tool_use_id"] == "t1" and not devolvido["is_error"]
    [uso] = cliente.get("/ia/uso").json()
    assert uso["tokens_entrada"] == 2000 and uso["tokens_saida"] == 200
    assert float(uso["custo_usd"]) == pytest.approx(0.006)


def test_limite_diario(cliente, monkeypatch):
    monkeypatch.setattr(settings, "ia_limite_diario", 1)
    usar(Falso([rodada_final()]))
    assert perguntar(cliente).status_code == 200
    assert perguntar(cliente).status_code == 429


def test_falha_da_ia_vira_mensagem_amigavel(cliente):
    erro = anthropic.APIConnectionError(request=httpx.Request("POST", "http://x"))
    usar(Falso(erro=erro))

    recebidos = eventos(perguntar(cliente))

    assert recebidos[0]["tipo"] == "erro"
    assert "Tente novamente" in recebidos[0]["mensagem"]


def test_sem_chave_a_ia_fica_desligada(cliente, monkeypatch):
    monkeypatch.setattr(settings, "anthropic_api_key", None)
    assert perguntar(cliente).status_code == 503


def test_outro_usuario_nao_pergunta_sobre_o_fundo(outro):
    usar(Falso())
    assert perguntar(outro).status_code == 404


def enviar_pdf(cliente, conteudo=b"%PDF-1.4 teste"):
    return cliente.post(
        "/notas", files={"arquivo": ("nota.pdf", conteudo, "application/pdf")}
    )


def nota(quantidade="100"):
    return NotaExtraida(
        data_pregao="2026-12-10",
        itens=[
            {
                "operacao": "compra",
                "ticker": "alfa3",
                "quantidade": quantidade,
                "preco": "24.50",
            }
        ],
    )


def test_nota_volta_para_revisao_e_nada_e_gravado(cliente):
    cliente.post("/ativos", json={"ticker": "ALFA3", "nome": "A", "tipo": "acao"})
    usar(Falso(nota=nota()))

    corpo = enviar_pdf(cliente).json()

    assert corpo["itens"][0]["ativo_id"] == 1
    assert corpo["itens"][0]["ticker"] == "ALFA3"
    assert cliente.get("/fundos/1/boletas").json() == []


def test_nota_com_numero_invalido_ou_arquivo_que_nao_e_pdf(cliente):
    usar(Falso(nota=nota(quantidade="-1")))
    assert enviar_pdf(cliente).status_code == 422
    assert enviar_pdf(cliente, b"nao sou pdf").status_code == 422
