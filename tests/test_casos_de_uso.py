from datetime import datetime
from decimal import Decimal
from uuid import uuid4

import pytest

from src.aplicacao.casos_de_uso.cadastrar_veiculo import CadastrarVeiculo
from src.aplicacao.casos_de_uso.consultar_veiculos import ConsultarVeiculos
from src.aplicacao.casos_de_uso.editar_veiculo import EditarVeiculo
from src.aplicacao.casos_de_uso.vender_veiculo import VenderVeiculo
from src.aplicacao.erros import PlacaJaCadastrada, VeiculoNaoEncontrado
from src.aplicacao.portas.entrada import DadosVeiculo
from src.aplicacao.portas.saida import RepositorioVeiculos
from src.dominio.veiculo import FUSO_LOJA, StatusVeiculo

CPF_VALIDO = "529.982.247-25"


class RepositorioEmMemoria(RepositorioVeiculos):
    def __init__(self):
        self.veiculos = {}

    def adicionar(self, veiculo):
        self.salvar(veiculo)

    def salvar(self, veiculo):
        for outro in self.listar(StatusVeiculo.A_VENDA):
            mesmo_status = veiculo.status is StatusVeiculo.A_VENDA
            mesma_placa = outro.placa == veiculo.placa and outro.id != veiculo.id
            if mesmo_status and mesma_placa:
                raise PlacaJaCadastrada("Placa já cadastrada")
        self.veiculos[veiculo.id] = veiculo

    def buscar(self, id):
        return self.veiculos.get(id)

    def buscar_para_alterar(self, id):
        return self.veiculos.get(id)

    def listar(self, status):
        filtrados = [v for v in self.veiculos.values() if v.status is status]
        return sorted(
            filtrados, key=lambda v: v.venda.preco_venda if v.venda else v.preco
        )


@pytest.fixture
def repositorio():
    return RepositorioEmMemoria()


def hoje():
    return datetime.now(FUSO_LOJA).date()


def dados(placa="ABC1D23", preco="65000.00"):
    return DadosVeiculo(placa, "Fiat", "Argo", 2022, "Prata", Decimal(preco))


def test_cadastra_e_encontra_o_veiculo(repositorio):
    veiculo = CadastrarVeiculo(repositorio).executar(dados())
    assert ConsultarVeiculos(repositorio).por_id(veiculo.id) == veiculo


def test_recusa_placa_repetida(repositorio):
    CadastrarVeiculo(repositorio).executar(dados())
    with pytest.raises(PlacaJaCadastrada):
        CadastrarVeiculo(repositorio).executar(dados())


def test_edita_o_veiculo(repositorio):
    veiculo = CadastrarVeiculo(repositorio).executar(dados())
    editado = EditarVeiculo(repositorio).executar(veiculo.id, dados(preco="60000.00"))
    assert editado.preco == Decimal("60000.00")


def test_vende_o_veiculo(repositorio):
    veiculo = CadastrarVeiculo(repositorio).executar(dados())
    vendido = VenderVeiculo(repositorio).executar(veiculo.id, CPF_VALIDO, hoje())
    assert vendido.status is StatusVeiculo.VENDIDO


def test_avisa_quando_o_veiculo_nao_existe(repositorio):
    with pytest.raises(VeiculoNaoEncontrado):
        ConsultarVeiculos(repositorio).por_id(uuid4())
    with pytest.raises(VeiculoNaoEncontrado):
        EditarVeiculo(repositorio).executar(uuid4(), dados())
    with pytest.raises(VeiculoNaoEncontrado):
        VenderVeiculo(repositorio).executar(uuid4(), CPF_VALIDO, hoje())


def test_listagens_separadas_e_do_mais_barato_ao_mais_caro(repositorio):
    cadastrar = CadastrarVeiculo(repositorio)
    caro = cadastrar.executar(dados("AAA1A11", "90000"))
    barato = cadastrar.executar(dados("BBB1B11", "30000"))
    vendido = cadastrar.executar(dados("CCC1C11", "50000"))
    VenderVeiculo(repositorio).executar(vendido.id, CPF_VALIDO, hoje())
    consultar = ConsultarVeiculos(repositorio)
    assert consultar.a_venda() == [barato, caro]
    assert consultar.vendidos() == [vendido]


def test_vendido_pode_voltar_a_loja_como_novo_cadastro(repositorio):
    primeiro = CadastrarVeiculo(repositorio).executar(dados())
    VenderVeiculo(repositorio).executar(primeiro.id, CPF_VALIDO, hoje())
    segundo = CadastrarVeiculo(repositorio).executar(dados())
    assert segundo.id != primeiro.id
    assert len(segundo.historico) == 1


def test_vendidos_sao_ordenados_pelo_preco_de_venda(repositorio):
    cadastrar = CadastrarVeiculo(repositorio)
    vender = VenderVeiculo(repositorio)
    a = cadastrar.executar(dados("AAA1A11", "100000"))
    b = cadastrar.executar(dados("BBB1B11", "95000"))
    vender.executar(a.id, CPF_VALIDO, hoje(), Decimal("90000"))
    vender.executar(b.id, CPF_VALIDO, hoje())
    assert ConsultarVeiculos(repositorio).vendidos() == [a, b]
