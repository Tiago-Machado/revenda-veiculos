from uuid import UUID

from src.aplicacao.erros import VeiculoNaoEncontrado
from src.aplicacao.portas.entrada import PortaConsultarVeiculos
from src.aplicacao.portas.saida import RepositorioVeiculos
from src.dominio.veiculo import StatusVeiculo, Veiculo


class ConsultarVeiculos(PortaConsultarVeiculos):
    def __init__(self, repositorio: RepositorioVeiculos):
        self._repositorio = repositorio

    def por_id(self, id: UUID) -> Veiculo:
        veiculo = self._repositorio.buscar(id)
        if veiculo is None:
            raise VeiculoNaoEncontrado("Veículo não encontrado")
        return veiculo

    def a_venda(self) -> list[Veiculo]:
        return self._repositorio.listar(StatusVeiculo.A_VENDA)

    def vendidos(self) -> list[Veiculo]:
        return self._repositorio.listar(StatusVeiculo.VENDIDO)
