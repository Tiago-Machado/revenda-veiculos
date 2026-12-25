from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends

from src.adaptadores.entrada.http.esquemas import (
    VeiculoEntrada,
    VeiculoSaida,
    VendaEntrada,
)
from src.aplicacao.casos_de_uso.cadastrar_veiculo import CadastrarVeiculo
from src.aplicacao.casos_de_uso.consultar_veiculos import ConsultarVeiculos
from src.aplicacao.casos_de_uso.editar_veiculo import EditarVeiculo
from src.aplicacao.casos_de_uso.vender_veiculo import VenderVeiculo
from src.aplicacao.portas.repositorio_veiculos import RepositorioVeiculos

router = APIRouter(prefix="/veiculos", tags=["Veículos"])


def obter_repositorio() -> RepositorioVeiculos:
    raise NotImplementedError("O main.py define qual repositório usar")


Repositorio = Annotated[RepositorioVeiculos, Depends(obter_repositorio)]


@router.post("", status_code=201, summary="Cadastrar veículo")
def cadastrar(entrada: VeiculoEntrada, repositorio: Repositorio) -> VeiculoSaida:
    veiculo = CadastrarVeiculo(repositorio).executar(entrada.para_dados())
    return VeiculoSaida.de_dominio(veiculo)


@router.get("/a-venda", summary="Listar à venda, do mais barato ao mais caro")
def listar_a_venda(repositorio: Repositorio) -> list[VeiculoSaida]:
    veiculos = ConsultarVeiculos(repositorio).a_venda()
    return [VeiculoSaida.de_dominio(v) for v in veiculos]


@router.get("/vendidos", summary="Listar vendidos, do mais barato ao mais caro")
def listar_vendidos(repositorio: Repositorio) -> list[VeiculoSaida]:
    veiculos = ConsultarVeiculos(repositorio).vendidos()
    return [VeiculoSaida.de_dominio(v) for v in veiculos]


@router.get("/{id}", summary="Consultar veículo e histórico")
def consultar(id: UUID, repositorio: Repositorio) -> VeiculoSaida:
    return VeiculoSaida.de_dominio(ConsultarVeiculos(repositorio).por_id(id))


@router.put("/{id}", summary="Editar veículo")
def editar(
    id: UUID, entrada: VeiculoEntrada, repositorio: Repositorio
) -> VeiculoSaida:
    veiculo = EditarVeiculo(repositorio).executar(id, entrada.para_dados())
    return VeiculoSaida.de_dominio(veiculo)


@router.post("/{id}/venda", summary="Vender veículo")
def vender(id: UUID, entrada: VendaEntrada, repositorio: Repositorio) -> VeiculoSaida:
    veiculo = VenderVeiculo(repositorio).executar(
        id, entrada.cpf_comprador, entrada.data_venda
    )
    return VeiculoSaida.de_dominio(veiculo)
