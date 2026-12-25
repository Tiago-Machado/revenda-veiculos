"""Portas de entrada: o que o mundo externo pode pedir à aplicação."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from uuid import UUID

from src.dominio.veiculo import Veiculo


@dataclass(frozen=True)
class DadosVeiculo:
    placa: str
    marca: str
    modelo: str
    ano: int
    cor: str
    preco: Decimal


class PortaCadastrarVeiculo(ABC):
    @abstractmethod
    def executar(self, dados: DadosVeiculo) -> Veiculo: ...


class PortaEditarVeiculo(ABC):
    @abstractmethod
    def executar(self, id: UUID, dados: DadosVeiculo) -> Veiculo: ...


class PortaVenderVeiculo(ABC):
    @abstractmethod
    def executar(
        self,
        id: UUID,
        cpf_comprador: str,
        data_venda: date,
        preco_venda: Decimal | None = None,
    ) -> Veiculo: ...


class PortaCancelarVenda(ABC):
    @abstractmethod
    def executar(self, id: UUID, motivo: str) -> Veiculo: ...


class PortaConsultarVeiculos(ABC):
    @abstractmethod
    def por_id(self, id: UUID) -> Veiculo: ...

    @abstractmethod
    def a_venda(self) -> list[Veiculo]: ...

    @abstractmethod
    def vendidos(self) -> list[Veiculo]: ...
