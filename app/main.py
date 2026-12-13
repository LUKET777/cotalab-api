from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.errors import erro_validacao
from app.routers import ativo, boleta, health

app = FastAPI()
app.add_exception_handler(RequestValidationError, erro_validacao)

app.include_router(health.router)
app.include_router(ativo.router)
app.include_router(boleta.router)