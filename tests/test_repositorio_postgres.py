"""Integração com um PostgreSQL real. Só roda com DATABASE_URL_TESTE definida."""

import os
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.adaptadores.saida.postgres.repositorio import RepositorioPostgres
from src.adaptadores.saida.postgres.tabelas import Base
from src.aplicacao.casos_de_uso.cadastrar_veiculo import CadastrarVeiculo
from src.aplicacao.casos_de_uso.cancelar_venda import CancelarVenda
from src.aplicacao.casos_de_uso.editar_veiculo import EditarVeiculo
from src.aplicacao.casos_de_uso.vender_veiculo import VenderVeiculo
from src.aplicacao.erros import PlacaJaCadastrada
from src.dominio.veiculo import StatusVeiculo, TipoRegistro, VeiculoJaVendido
from tests.test_casos_de_uso import CPF_VALIDO, dados, hoje

URL = os.getenv("DATABASE_URL_TESTE")

pytestmark = pytest.mark.skipif(not URL, reason="DATABASE_URL_TESTE não definida")


@pytest.fixture
def nova_sessao():
    engine = create_engine(URL)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield sessionmaker(engine)
    engine.dispose()


def test_grava_e_recupera_veiculo_com_historico(nova_sessao):
    with nova_sessao() as sessao:
        repositorio = RepositorioPostgres(sessao)
        veiculo = CadastrarVeiculo(repositorio).executar(dados())
        EditarVeiculo(repositorio).executar(veiculo.id, dados(preco="60000.00"))
        VenderVeiculo(repositorio).executar(veiculo.id, CPF_VALIDO, hoje())
    with nova_sessao() as sessao:
        lido = RepositorioPostgres(sessao).buscar(veiculo.id)
    assert lido.venda.preco_venda == Decimal("60000.00")
    assert [r.tipo for r in lido.historico] == [
        TipoRegistro.CADASTRO,
        TipoRegistro.EDICAO,
        TipoRegistro.VENDA,
    ]


def test_recusa_placa_repetida(nova_sessao):
    with nova_sessao() as sessao:
        CadastrarVeiculo(RepositorioPostgres(sessao)).executar(dados())
        with pytest.raises(PlacaJaCadastrada):
            CadastrarVeiculo(RepositorioPostgres(sessao)).executar(dados())


def test_lista_do_mais_barato_ao_mais_caro(nova_sessao):
    with nova_sessao() as sessao:
        repositorio = RepositorioPostgres(sessao)
        CadastrarVeiculo(repositorio).executar(dados("AAA1A11", "90000"))
        CadastrarVeiculo(repositorio).executar(dados("BBB1B11", "30000"))
        lista = repositorio.listar(StatusVeiculo.A_VENDA)
    assert [v.placa.codigo for v in lista] == ["BBB1B11", "AAA1A11"]


def test_vendas_simultaneas_so_uma_e_aceita(nova_sessao):
    with nova_sessao() as sessao:
        veiculo = CadastrarVeiculo(RepositorioPostgres(sessao)).executar(dados())

    def tentar_vender(_):
        with nova_sessao() as sessao:
            try:
                caso = VenderVeiculo(RepositorioPostgres(sessao))
                caso.executar(veiculo.id, CPF_VALIDO, hoje())
                return True
            except VeiculoJaVendido:
                return False

    with ThreadPoolExecutor(5) as executor:
        assert sum(executor.map(tentar_vender, range(5))) == 1


def test_cancelamento_limpa_a_venda_no_banco(nova_sessao):
    with nova_sessao() as sessao:
        repositorio = RepositorioPostgres(sessao)
        veiculo = CadastrarVeiculo(repositorio).executar(dados())
        VenderVeiculo(repositorio).executar(veiculo.id, CPF_VALIDO, hoje())
        CancelarVenda(repositorio).executar(veiculo.id, "Desistência")
    with nova_sessao() as sessao:
        lido = RepositorioPostgres(sessao).buscar(veiculo.id)
    assert lido.venda is None
    assert lido.historico[-1].detalhe == "Desistência"


def test_carro_que_voltou_impede_cancelar_a_venda_antiga(nova_sessao):
    with nova_sessao() as sessao:
        repositorio = RepositorioPostgres(sessao)
        antigo = CadastrarVeiculo(repositorio).executar(dados())
        VenderVeiculo(repositorio).executar(antigo.id, CPF_VALIDO, hoje())
        CadastrarVeiculo(repositorio).executar(dados())
        with pytest.raises(PlacaJaCadastrada):
            CancelarVenda(repositorio).executar(antigo.id, "Desistência")
        assert repositorio.buscar(antigo.id).status is StatusVeiculo.VENDIDO
