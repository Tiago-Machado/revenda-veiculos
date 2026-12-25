import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.adaptadores.entrada.http.erros import registrar_erros
from src.adaptadores.entrada.http.rotas import obter_repositorio, router
from src.adaptadores.saida.postgres.repositorio import RepositorioPostgres
from src.adaptadores.saida.postgres.tabelas import Base

URL_LOCAL = "postgresql+psycopg://revenda:revenda@localhost:5432/revenda"

engine = create_engine(os.getenv("DATABASE_URL", URL_LOCAL), pool_pre_ping=True)
Sessao = sessionmaker(engine)


def fornecer_repositorio():
    with Sessao() as sessao:
        yield RepositorioPostgres(sessao)


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Revenda de Veículos", version="1.0.0", lifespan=ciclo_de_vida)
app.include_router(router)
app.dependency_overrides[obter_repositorio] = fornecer_repositorio
registrar_erros(app)


@app.get("/health", tags=["Infra"])
def health():
    return {"status": "ok"}
