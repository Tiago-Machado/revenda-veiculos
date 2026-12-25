from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from enum import Enum
from uuid import UUID, uuid4

from src.dominio.cpf import CPF
from src.dominio.placa import Placa

FUSO_LOJA = timezone(timedelta(hours=-3))
DESCONTO_MAXIMO = Decimal("0.10")
PRAZO_CANCELAMENTO = timedelta(days=7)


class DadosInvalidos(ValueError):
    pass


class VeiculoJaVendido(Exception):
    pass


class VeiculoNaoVendido(Exception):
    pass


class StatusVeiculo(str, Enum):
    A_VENDA = "A_VENDA"
    VENDIDO = "VENDIDO"


class TipoRegistro(str, Enum):
    CADASTRO = "CADASTRO"
    EDICAO = "EDICAO"
    VENDA = "VENDA"
    CANCELAMENTO = "CANCELAMENTO"


@dataclass(frozen=True)
class RegistroHistorico:
    tipo: TipoRegistro
    ocorrido_em: datetime
    detalhe: str | None = None


@dataclass(frozen=True)
class Venda:
    cpf_comprador: CPF
    data_venda: date
    preco_venda: Decimal


@dataclass
class Veiculo:
    placa: Placa
    marca: str
    modelo: str
    ano: int
    cor: str
    preco: Decimal
    id: UUID = field(default_factory=uuid4)
    status: StatusVeiculo = StatusVeiculo.A_VENDA
    venda: Venda | None = None
    historico: list[RegistroHistorico] = field(default_factory=list)

    @classmethod
    def cadastrar(cls, placa, marca, modelo, ano, cor, preco) -> "Veiculo":
        cls._validar(marca, modelo, ano, cor, preco)
        veiculo = cls(placa, marca, modelo, ano, cor, preco)
        veiculo._registrar(TipoRegistro.CADASTRO)
        return veiculo

    def editar(self, placa, marca, modelo, ano, cor, preco) -> None:
        self._exigir_a_venda()
        self._validar(marca, modelo, ano, cor, preco)
        self.placa = placa
        self.marca = marca
        self.modelo = modelo
        self.ano = ano
        self.cor = cor
        self.preco = preco
        self._registrar(TipoRegistro.EDICAO)

    def vender(
        self, cpf_comprador: CPF, data_venda: date, preco_venda: Decimal | None = None
    ) -> None:
        self._exigir_a_venda()
        if data_venda > datetime.now(FUSO_LOJA).date():
            raise DadosInvalidos("A data da venda não pode estar no futuro")
        if data_venda < self._data_do_cadastro():
            raise DadosInvalidos("A data da venda não pode ser anterior ao cadastro")
        if preco_venda is None:
            preco_venda = self.preco
        self._validar_preco_venda(preco_venda)
        self.venda = Venda(cpf_comprador, data_venda, preco_venda)
        self.status = StatusVeiculo.VENDIDO
        self._registrar(TipoRegistro.VENDA)

    def cancelar_venda(self, motivo: str) -> None:
        if self.venda is None:
            raise VeiculoNaoVendido("O veículo não está vendido")
        if not motivo.strip():
            raise DadosInvalidos("O motivo do cancelamento é obrigatório")
        hoje = datetime.now(FUSO_LOJA).date()
        if hoje - self.venda.data_venda > PRAZO_CANCELAMENTO:
            raise DadosInvalidos("O prazo para cancelar a venda terminou")
        self.venda = None
        self.status = StatusVeiculo.A_VENDA
        self._registrar(TipoRegistro.CANCELAMENTO, motivo.strip())

    def _validar_preco_venda(self, preco_venda: Decimal) -> None:
        if not preco_venda.is_finite() or preco_venda > self.preco:
            raise DadosInvalidos("O preço de venda não pode superar o anunciado")
        if preco_venda < self.preco * (1 - DESCONTO_MAXIMO):
            raise DadosInvalidos("O desconto máximo é de 10% do preço anunciado")

    def _exigir_a_venda(self) -> None:
        if self.status is not StatusVeiculo.A_VENDA:
            raise VeiculoJaVendido("O veículo já foi vendido")

    def _data_do_cadastro(self) -> date:
        return self.historico[0].ocorrido_em.astimezone(FUSO_LOJA).date()

    def _registrar(self, tipo: TipoRegistro, detalhe: str | None = None) -> None:
        agora = datetime.now(timezone.utc)
        self.historico.append(RegistroHistorico(tipo, agora, detalhe))

    @staticmethod
    def _validar(marca, modelo, ano, cor, preco) -> None:
        if not (marca.strip() and modelo.strip() and cor.strip()):
            raise DadosInvalidos("Marca, modelo e cor são obrigatórios")
        if not 1900 <= ano <= datetime.now(FUSO_LOJA).year + 1:
            raise DadosInvalidos("Ano inválido")
        if not preco.is_finite() or preco <= 0:
            raise DadosInvalidos("O preço deve ser maior que zero")
