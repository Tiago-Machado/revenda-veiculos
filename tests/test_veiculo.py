from datetime import datetime, timedelta
from decimal import Decimal

import pytest

from src.dominio.cpf import CPF
from src.dominio.placa import Placa
from src.dominio.veiculo import (
    FUSO_LOJA,
    DadosInvalidos,
    StatusVeiculo,
    TipoRegistro,
    Veiculo,
    VeiculoJaVendido,
)

CPF_VALIDO = CPF("529.982.247-25")


def hoje():
    return datetime.now(FUSO_LOJA).date()


def dados(**mudancas):
    base = dict(
        placa=Placa("ABC1D23"),
        marca="Fiat",
        modelo="Argo",
        ano=2022,
        cor="Prata",
        preco=Decimal("65000.00"),
    )
    return base | mudancas


def tipos(veiculo):
    return [registro.tipo for registro in veiculo.historico]


def test_cadastro_comeca_a_venda_e_gera_historico():
    veiculo = Veiculo.cadastrar(**dados())
    assert veiculo.status is StatusVeiculo.A_VENDA
    assert tipos(veiculo) == [TipoRegistro.CADASTRO]


@pytest.mark.parametrize("preco", ["0", "-1"])
def test_recusa_preco_invalido(preco):
    with pytest.raises(DadosInvalidos):
        Veiculo.cadastrar(**dados(preco=Decimal(preco)))


def test_recusa_ano_invalido():
    with pytest.raises(DadosInvalidos):
        Veiculo.cadastrar(**dados(ano=1800))


def test_edicao_altera_e_gera_historico():
    veiculo = Veiculo.cadastrar(**dados())
    veiculo.editar(**dados(preco=Decimal("60000.00")))
    assert veiculo.preco == Decimal("60000.00")
    assert tipos(veiculo) == [TipoRegistro.CADASTRO, TipoRegistro.EDICAO]


def test_edicao_invalida_nao_altera_nada():
    veiculo = Veiculo.cadastrar(**dados())
    with pytest.raises(DadosInvalidos):
        veiculo.editar(**dados(marca="", preco=Decimal("1")))
    assert veiculo.preco == Decimal("65000.00")
    assert tipos(veiculo) == [TipoRegistro.CADASTRO]


def test_venda_guarda_preco_e_muda_status():
    veiculo = Veiculo.cadastrar(**dados())
    veiculo.vender(CPF_VALIDO, hoje())
    assert veiculo.status is StatusVeiculo.VENDIDO
    assert veiculo.venda.preco_venda == Decimal("65000.00")
    assert tipos(veiculo) == [TipoRegistro.CADASTRO, TipoRegistro.VENDA]


def test_vendido_nao_pode_ser_editado_nem_vendido_de_novo():
    veiculo = Veiculo.cadastrar(**dados())
    veiculo.vender(CPF_VALIDO, hoje())
    with pytest.raises(VeiculoJaVendido):
        veiculo.editar(**dados())
    with pytest.raises(VeiculoJaVendido):
        veiculo.vender(CPF_VALIDO, hoje())


def test_recusa_venda_no_futuro():
    veiculo = Veiculo.cadastrar(**dados())
    with pytest.raises(DadosInvalidos):
        veiculo.vender(CPF_VALIDO, hoje() + timedelta(days=1))


def test_recusa_venda_anterior_ao_cadastro():
    veiculo = Veiculo.cadastrar(**dados())
    with pytest.raises(DadosInvalidos):
        veiculo.vender(CPF_VALIDO, hoje() - timedelta(days=1))
