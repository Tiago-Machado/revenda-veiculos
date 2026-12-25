from uuid import UUID

from src.aplicacao.erros import VeiculoNaoEncontrado
from src.aplicacao.portas.entrada import DadosVeiculo, PortaEditarVeiculo
from src.aplicacao.portas.saida import RepositorioVeiculos
from src.dominio.placa import Placa
from src.dominio.veiculo import Veiculo


class EditarVeiculo(PortaEditarVeiculo):
    def __init__(self, repositorio: RepositorioVeiculos):
        self._repositorio = repositorio

    def executar(self, id: UUID, dados: DadosVeiculo) -> Veiculo:
        veiculo = self._repositorio.buscar_para_alterar(id)
        if veiculo is None:
            raise VeiculoNaoEncontrado("Veículo não encontrado")
        veiculo.editar(
            Placa(dados.placa),
            dados.marca,
            dados.modelo,
            dados.ano,
            dados.cor,
            dados.preco,
        )
        self._repositorio.salvar(veiculo)
        return veiculo
