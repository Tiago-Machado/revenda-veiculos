from datetime import date
from decimal import Decimal
from uuid import UUID

from src.aplicacao.erros import VeiculoNaoEncontrado
from src.aplicacao.portas.entrada import PortaVenderVeiculo
from src.aplicacao.portas.saida import RepositorioVeiculos
from src.dominio.cpf import CPF
from src.dominio.veiculo import Veiculo


class VenderVeiculo(PortaVenderVeiculo):
    def __init__(self, repositorio: RepositorioVeiculos):
        self._repositorio = repositorio

    def executar(
        self,
        id: UUID,
        cpf_comprador: str,
        data_venda: date,
        preco_venda: Decimal | None = None,
    ) -> Veiculo:
        veiculo = self._repositorio.buscar_para_alterar(id)
        if veiculo is None:
            raise VeiculoNaoEncontrado("Veículo não encontrado")
        veiculo.vender(CPF(cpf_comprador), data_venda, preco_venda)
        self._repositorio.salvar(veiculo)
        return veiculo
