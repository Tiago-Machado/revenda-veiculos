from src.aplicacao.portas.entrada import DadosVeiculo, PortaCadastrarVeiculo
from src.aplicacao.portas.saida import RepositorioVeiculos
from src.dominio.placa import Placa
from src.dominio.veiculo import Veiculo


class CadastrarVeiculo(PortaCadastrarVeiculo):
    def __init__(self, repositorio: RepositorioVeiculos):
        self._repositorio = repositorio

    def executar(self, dados: DadosVeiculo) -> Veiculo:
        veiculo = Veiculo.cadastrar(
            Placa(dados.placa),
            dados.marca,
            dados.modelo,
            dados.ano,
            dados.cor,
            dados.preco,
        )
        self._repositorio.adicionar(veiculo)
        return veiculo
