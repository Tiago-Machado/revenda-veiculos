from datetime import datetime
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from src.adaptadores.entrada.http.rotas import obter_casos_de_uso
from src.dominio.veiculo import FUSO_LOJA
from src.main import app, montar_casos_de_uso
from tests.test_casos_de_uso import RepositorioEmMemoria


@pytest.fixture
def api():
    original = app.dependency_overrides[obter_casos_de_uso]
    casos = montar_casos_de_uso(RepositorioEmMemoria())
    app.dependency_overrides[obter_casos_de_uso] = lambda: casos
    yield TestClient(app)
    app.dependency_overrides[obter_casos_de_uso] = original


def corpo(**mudancas):
    base = {
        "placa": "ABC1D23",
        "marca": "Fiat",
        "modelo": "Argo",
        "ano": 2022,
        "cor": "Prata",
        "preco": 65000,
    }
    return base | mudancas


def venda(cpf="529.982.247-25"):
    hoje = datetime.now(FUSO_LOJA).date().isoformat()
    return {"cpf_comprador": cpf, "data_venda": hoje}


def cadastrar(api, **mudancas):
    return api.post("/veiculos", json=corpo(**mudancas)).json()["id"]


def test_cadastra(api):
    resposta = api.post("/veiculos", json=corpo())
    assert resposta.status_code == 201
    assert resposta.json()["status"] == "A_VENDA"


def test_recusa_placa_repetida(api):
    cadastrar(api)
    assert api.post("/veiculos", json=corpo()).status_code == 409


def test_recusa_dados_invalidos(api):
    assert api.post("/veiculos", json=corpo(preco=0)).status_code == 422
    assert api.post("/veiculos", json=corpo(placa="123")).status_code == 422


def test_edita_e_registra_no_historico(api):
    id = cadastrar(api)
    resposta = api.put(f"/veiculos/{id}", json=corpo(cor="Azul"))
    assert resposta.status_code == 200
    assert resposta.json()["cor"] == "Azul"
    tipos = [r["tipo"] for r in resposta.json()["historico"]]
    assert tipos == ["CADASTRO", "EDICAO"]


def test_vende_uma_unica_vez_e_mascara_o_cpf(api):
    id = cadastrar(api)
    primeira = api.post(f"/veiculos/{id}/venda", json=venda())
    assert primeira.status_code == 200
    assert primeira.json()["venda"]["cpf_comprador"] == "***.982.247-**"
    assert api.post(f"/veiculos/{id}/venda", json=venda()).status_code == 409


def test_recusa_cpf_invalido(api):
    id = cadastrar(api)
    resposta = api.post(f"/veiculos/{id}/venda", json=venda("111.111.111-11"))
    assert resposta.status_code == 422


def test_veiculo_inexistente(api):
    assert api.get(f"/veiculos/{uuid4()}").status_code == 404


def test_lista_do_mais_barato_ao_mais_caro(api):
    cadastrar(api, placa="AAA1A11", preco=90000)
    cadastrar(api, placa="BBB1B11", preco=30000)
    placas = [v["placa"] for v in api.get("/veiculos/a-venda").json()]
    assert placas == ["BBB1B11", "AAA1A11"]


def test_vende_com_desconto_e_cancela(api):
    id = cadastrar(api)
    vendido = api.post(f"/veiculos/{id}/venda", json=venda() | {"preco_venda": 60000})
    assert vendido.json()["venda"]["preco_venda"] == "60000"
    url = f"/veiculos/{id}/venda/cancelamento"
    cancelado = api.post(url, json={"motivo": "Desistência"})
    assert cancelado.status_code == 200
    assert cancelado.json()["status"] == "A_VENDA"
    assert cancelado.json()["historico"][-1]["detalhe"] == "Desistência"
    assert api.post(url, json={"motivo": "De novo"}).status_code == 409
