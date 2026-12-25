"""Porta de saída: o que a aplicação precisa do mundo externo."""

from abc import ABC, abstractmethod
from uuid import UUID

from src.dominio.veiculo import StatusVeiculo, Veiculo


class RepositorioVeiculos(ABC):
    @abstractmethod
    def adicionar(self, veiculo: Veiculo) -> None:
        """Grava um veículo novo. Lança PlacaJaCadastrada se a placa estiver à venda."""

    @abstractmethod
    def salvar(self, veiculo: Veiculo) -> None:
        """Grava as alterações. Lança PlacaJaCadastrada se a placa estiver à venda."""

    @abstractmethod
    def buscar(self, id: UUID) -> Veiculo | None:
        """Busca para leitura."""

    @abstractmethod
    def buscar_para_alterar(self, id: UUID) -> Veiculo | None:
        """Busca e trava o veículo, impedindo duas vendas ao mesmo tempo."""

    @abstractmethod
    def listar(self, status: StatusVeiculo) -> list[Veiculo]:
        """Lista por status, do menor para o maior preço (o de venda, nos vendidos)."""
