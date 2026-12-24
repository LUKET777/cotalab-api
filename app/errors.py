from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class ErroDeNegocio(Exception):
    """Regra do fundo quebrada. O main transforma em resposta HTTP."""

    status = 409
    mensagem = "Operação não permitida"

    def __init__(self, mensagem: str | None = None):
        if mensagem:
            self.mensagem = mensagem
        super().__init__(self.mensagem)


class NaoEncontrado(ErroDeNegocio):
    status = 404
    mensagem = "Registro não encontrado"


async def erro_de_negocio(request: Request, exc: ErroDeNegocio):
    return JSONResponse(status_code=exc.status, content={"detail": exc.mensagem})


MENSAGENS = {
    "missing": "campo obrigatório",
    "string_type": "deve ser um texto",
    "string_too_short": "deve ter no mínimo {min_length} caractere(s)",
    "string_too_long": "deve ter no máximo {max_length} caracteres",
    "literal_error": "valor inválido, use um destes: {expected}",
    "int_parsing": "deve ser um número inteiro",
    "json_invalid": "JSON mal formatado",
    "value_error": "{error}",
    "greater_than": "deve ser maior que {gt}",
    "decimal_parsing": "deve ser um número",
    "decimal_max_digits": "deve ter no máximo {max_digits} dígitos",
    "decimal_max_places": "deve ter no máximo {decimal_places} casas decimais",
    "decimal_whole_digits": "deve ter no máximo {whole_digits} dígitos antes da vírgula",
    "date_from_datetime_parsing": "data inválida, use o formato AAAA-MM-DD",
    "date_parsing": "data inválida, use o formato AAAA-MM-DD",
    "greater_than_equal": "deve ser no mínimo {ge}",
    "too_short": "deve ter no mínimo {min_length} item(ns)",
    "too_long": "deve ter no máximo {max_length} itens",
}


async def erro_validacao(request: Request, exc: RequestValidationError):
    erros = []
    for erro in exc.errors():
        modelo = MENSAGENS.get(erro["type"], "valor inválido")
        mensagem = modelo.format(**erro.get("ctx", {}))
        erros.append(
            {"campo": erro["loc"][-1], "mensagem": mensagem.replace(" or ", " ou ")}
        )
    return JSONResponse(status_code=422, content={"detail": erros})
