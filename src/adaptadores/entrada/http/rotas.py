from dataclasses import dataclass
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends

from src.adaptadores.entrada.http.esquemas import (
    CancelamentoEntrada,
    VeiculoEntrada,
    VeiculoSaida,
    VendaEntrada,
)
from src.aplicacao.portas.entrada import (
    PortaCadastrarVeiculo,
    PortaCancelarVenda,
    PortaConsultarVeiculos,
    PortaEditarVeiculo,
    PortaVenderVeiculo,
)

router = APIRouter(prefix="/veiculos", tags=["Veículos"])


@dataclass(frozen=True)
class CasosDeUso:
    cadastrar: PortaCadastrarVeiculo
    editar: PortaEditarVeiculo
    vender: PortaVenderVeiculo
    cancelar_venda: PortaCancelarVenda
    consultar: PortaConsultarVeiculos


def obter_casos_de_uso() -> CasosDeUso:
    raise NotImplementedError("O main.py define quais casos de uso usar")


Casos = Annotated[CasosDeUso, Depends(obter_casos_de_uso)]


@router.post("", status_code=201, summary="Cadastrar veículo")
def cadastrar(entrada: VeiculoEntrada, casos: Casos) -> VeiculoSaida:
    veiculo = casos.cadastrar.executar(entrada.para_dados())
    return VeiculoSaida.de_dominio(veiculo)


@router.get("/a-venda", summary="Listar à venda, do mais barato ao mais caro")
def listar_a_venda(casos: Casos) -> list[VeiculoSaida]:
    veiculos = casos.consultar.a_venda()
    return [VeiculoSaida.de_dominio(v) for v in veiculos]


@router.get("/vendidos", summary="Listar vendidos, do mais barato ao mais caro")
def listar_vendidos(casos: Casos) -> list[VeiculoSaida]:
    veiculos = casos.consultar.vendidos()
    return [VeiculoSaida.de_dominio(v) for v in veiculos]


@router.get("/{id}", summary="Consultar veículo e histórico")
def consultar(id: UUID, casos: Casos) -> VeiculoSaida:
    return VeiculoSaida.de_dominio(casos.consultar.por_id(id))


@router.put("/{id}", summary="Editar veículo")
def editar(id: UUID, entrada: VeiculoEntrada, casos: Casos) -> VeiculoSaida:
    veiculo = casos.editar.executar(id, entrada.para_dados())
    return VeiculoSaida.de_dominio(veiculo)


@router.post("/{id}/venda", summary="Vender veículo")
def vender(id: UUID, entrada: VendaEntrada, casos: Casos) -> VeiculoSaida:
    veiculo = casos.vender.executar(
        id, entrada.cpf_comprador, entrada.data_venda, entrada.preco_venda
    )
    return VeiculoSaida.de_dominio(veiculo)


@router.post("/{id}/venda/cancelamento", summary="Cancelar venda")
def cancelar_venda(
    id: UUID, entrada: CancelamentoEntrada, casos: Casos
) -> VeiculoSaida:
    return VeiculoSaida.de_dominio(casos.cancelar_venda.executar(id, entrada.motivo))
