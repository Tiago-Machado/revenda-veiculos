from uuid import UUID

from src.aplicacao.erros import VeiculoNaoEncontrado
from src.aplicacao.portas.entrada import PortaCancelarVenda
from src.aplicacao.portas.saida import RepositorioVeiculos
from src.dominio.veiculo import Veiculo


class CancelarVenda(PortaCancelarVenda):
    def __init__(self, repositorio: RepositorioVeiculos):
        self._repositorio = repositorio

    def executar(self, id: UUID, motivo: str) -> Veiculo:
        veiculo = self._repositorio.buscar_para_alterar(id)
        if veiculo is None:
            raise VeiculoNaoEncontrado("Veículo não encontrado")
        veiculo.cancelar_venda(motivo)
        self._repositorio.salvar(veiculo)
        return veiculo
