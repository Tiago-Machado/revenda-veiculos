from dataclasses import dataclass
from decimal import Decimal

from src.aplicacao.portas.repositorio_veiculos import RepositorioVeiculos
from src.dominio.placa import Placa
from src.dominio.veiculo import Veiculo


@dataclass(frozen=True)
class DadosVeiculo:
    placa: str
    marca: str
    modelo: str
    ano: int
    cor: str
    preco: Decimal


class CadastrarVeiculo:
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
