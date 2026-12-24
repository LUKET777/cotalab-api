"""Descrição, exemplo e erros de cada rota, para o /docs (contrato do front)."""

DESCRICOES_DE_ERRO = {
    401: "Sem login ou token vencido",
    404: "Registro não encontrado (ou de outro usuário)",
    409: "Regra de negócio não permite a operação",
    413: "Arquivo grande demais",
    422: "Dados inválidos, com a mensagem de cada campo",
    429: "Limite diário de uso da IA atingido",
    502: "A API de IA falhou",
    503: "Serviço indisponível",
}


def doc(resumo: str, descricao: str, exemplo=None, erros=(), status: int = 200) -> dict:
    respostas: dict = {
        codigo: {"description": DESCRICOES_DE_ERRO[codigo]} for codigo in erros
    }
    if exemplo is not None:
        respostas[status] = {"content": {"application/json": {"example": exemplo}}}
    return {
        "summary": resumo,
        "description": descricao,
        "responses": respostas,
        "status_code": status,
    }
