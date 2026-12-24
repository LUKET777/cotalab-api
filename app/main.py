from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.errors import ErroDeNegocio, erro_de_negocio, erro_validacao
from app.routers import ativo, auth, boleta, fundo, health, preco

app = FastAPI(
    title="CotaLab API",
    description="Mini backoffice de um fundo de investimentos fictício.",
    version="1.0.0",
)
app.add_exception_handler(RequestValidationError, erro_validacao)
app.add_exception_handler(ErroDeNegocio, erro_de_negocio)

for modulo in (health, auth, ativo, fundo, boleta, preco):
    app.include_router(modulo.router)
