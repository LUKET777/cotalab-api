from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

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