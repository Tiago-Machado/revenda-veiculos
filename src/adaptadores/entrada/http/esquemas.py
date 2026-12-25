from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field

from src.aplicacao.portas.entrada import DadosVeiculo
from src.dominio.veiculo import StatusVeiculo, TipoRegistro, Veiculo


class VeiculoEntrada(BaseModel):
    placa: str = Field(examples=["ABC1D23"])
    marca: str = Field(min_length=1, max_length=60, examples=["Fiat"])
    modelo: str = Field(min_length=1, max_length=60, examples=["Argo"])
    ano: int = Field(examples=[2022])
    cor: str = Field(min_length=1, max_length=30, examples=["Prata"])
    preco: Decimal = Field(gt=0, max_digits=12, decimal_places=2, examples=[65000])

    def para_dados(self) -> DadosVeiculo:
        return DadosVeiculo(**self.model_dump())


class VendaEntrada(BaseModel):
    cpf_comprador: str = Field(examples=["529.982.247-25"])
    data_venda: date
    preco_venda: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=12,
        decimal_places=2,
        description="Preço negociado. Se omitido, vale o preço anunciado.",
        examples=[62000],
    )


class CancelamentoEntrada(BaseModel):
    motivo: str = Field(
        min_length=1, max_length=200, examples=["Financiamento recusado"]
    )


class RegistroSaida(BaseModel):
    tipo: TipoRegistro
    ocorrido_em: datetime
    detalhe: str | None


class VendaSaida(BaseModel):
    cpf_comprador: str
    data_venda: date
    preco_venda: Decimal


class VeiculoSaida(BaseModel):
    id: UUID
    placa: str
    marca: str
    modelo: str
    ano: int
    cor: str
    preco: Decimal
    status: StatusVeiculo
    venda: VendaSaida | None
    historico: list[RegistroSaida]

    @classmethod
    def de_dominio(cls, veiculo: Veiculo) -> "VeiculoSaida":
        venda = None
        if veiculo.venda:
            venda = VendaSaida(
                cpf_comprador=veiculo.venda.cpf_comprador.mascarado,
                data_venda=veiculo.venda.data_venda,
                preco_venda=veiculo.venda.preco_venda,
            )
        return cls(
            id=veiculo.id,
            placa=veiculo.placa.codigo,
            marca=veiculo.marca,
            modelo=veiculo.modelo,
            ano=veiculo.ano,
            cor=veiculo.cor,
            preco=veiculo.preco,
            status=veiculo.status,
            venda=venda,
            historico=[
                RegistroSaida(tipo=r.tipo, ocorrido_em=r.ocorrido_em, detalhe=r.detalhe)
                for r in veiculo.historico
            ],
        )
