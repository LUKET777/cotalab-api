from app.main import app


def test_toda_rota_tem_descricao_e_exemplo():
    for caminho, operacoes in app.openapi()["paths"].items():
        for metodo, operacao in operacoes.items():
            rota = f"{metodo.upper()} {caminho}"
            assert operacao.get("description"), rota
            sucesso = [c for c in operacao["responses"] if c.startswith("2")]
            if sucesso == ["204"] or caminho.endswith("/assistente"):
                continue
            conteudo = operacao["responses"][sucesso[0]]["content"]
            assert "example" in conteudo["application/json"], rota
