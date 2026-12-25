import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.adaptadores.entrada.http.erros import registrar_erros
from src.adaptadores.entrada.http.rotas import CasosDeUso, obter_casos_de_uso, router
from src.adaptadores.saida.postgres.repositorio import RepositorioPostgres
from src.adaptadores.saida.postgres.tabelas import Base
from src.aplicacao.casos_de_uso.cadastrar_veiculo import CadastrarVeiculo
from src.aplicacao.casos_de_uso.cancelar_venda import CancelarVenda
from src.aplicacao.casos_de_uso.consultar_veiculos import ConsultarVeiculos
from src.aplicacao.casos_de_uso.editar_veiculo import EditarVeiculo
from src.aplicacao.casos_de_uso.vender_veiculo import VenderVeiculo
from src.aplicacao.portas.saida import RepositorioVeiculos

engine = create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True)
Sessao = sessionmaker(engine)


def montar_casos_de_uso(repositorio: RepositorioVeiculos) -> CasosDeUso:
    return CasosDeUso(
        cadastrar=CadastrarVeiculo(repositorio),
        editar=EditarVeiculo(repositorio),
        vender=VenderVeiculo(repositorio),
        cancelar_venda=CancelarVenda(repositorio),
        consultar=ConsultarVeiculos(repositorio),
    )


def fornecer_casos_de_uso():
    with Sessao() as sessao:
        yield montar_casos_de_uso(RepositorioPostgres(sessao))


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Revenda de Veículos", version="1.0.0", lifespan=ciclo_de_vida)
app.include_router(router)
app.dependency_overrides[obter_casos_de_uso] = fornecer_casos_de_uso
registrar_erros(app)


@app.get("/health", tags=["Infra"])
def health():
    return {"status": "ok"}
