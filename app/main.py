from fastapi import FastAPI
from app.routers import ativo, health

app = FastAPI()
app.include_router(health.router)
app.include_router(ativo.router)