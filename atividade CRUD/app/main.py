"""Ponto de entrada da API da Cidadela."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import create_db_and_tables
from app.routers import casas, personagens


@asynccontextmanager
async def lifespan(_: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(
    title="API da Cidadela",
    description="Cadastro de personagens e casas de Westeros.",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(personagens.router)
app.include_router(casas.router)


@app.get("/", tags=["Status"])
def raiz() -> dict[str, str]:
    return {"mensagem": "Bem-vindo à API da Cidadela", "documentacao": "/docs"}
