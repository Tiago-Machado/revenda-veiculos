from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.adaptadores.saida.postgres.tabelas import HistoricoTabela, VeiculoTabela
from src.aplicacao.erros import PlacaJaCadastrada
from src.aplicacao.portas.saida import RepositorioVeiculos
from src.dominio.cpf import CPF
from src.dominio.placa import Placa
from src.dominio.veiculo import (
    RegistroHistorico,
    StatusVeiculo,
    TipoRegistro,
    Veiculo,
    Venda,
)


class RepositorioPostgres(RepositorioVeiculos):
    def __init__(self, sessao: Session):
        self._sessao = sessao

    def adicionar(self, veiculo: Veiculo) -> None:
        linha = VeiculoTabela(id=veiculo.id)
        self._copiar(veiculo, linha)
        self._sessao.add(linha)
        self._confirmar()

    def salvar(self, veiculo: Veiculo) -> None:
        linha = self._sessao.get_one(VeiculoTabela, veiculo.id)
        self._copiar(veiculo, linha)
        self._confirmar()

    def buscar(self, id: UUID) -> Veiculo | None:
        linha = self._sessao.get(VeiculoTabela, id)
        return self._para_dominio(linha) if linha else None

    def buscar_para_alterar(self, id: UUID) -> Veiculo | None:
        consulta = select(VeiculoTabela).where(VeiculoTabela.id == id)
        linha = self._sessao.scalar(consulta.with_for_update())
        return self._para_dominio(linha) if linha else None

    def listar(self, status: StatusVeiculo) -> list[Veiculo]:
        vendido = status is StatusVeiculo.VENDIDO
        preco = VeiculoTabela.preco_venda if vendido else VeiculoTabela.preco
        consulta = (
            select(VeiculoTabela)
            .where(VeiculoTabela.status == status.value)
            .order_by(preco, VeiculoTabela.placa)
        )
        return [self._para_dominio(linha) for linha in self._sessao.scalars(consulta)]

    def _confirmar(self) -> None:
        try:
            self._sessao.commit()
        except IntegrityError as erro:
            self._sessao.rollback()
            raise PlacaJaCadastrada(
                "Já existe um veículo à venda com esta placa"
            ) from erro

    @staticmethod
    def _copiar(veiculo: Veiculo, linha: VeiculoTabela) -> None:
        linha.placa = veiculo.placa.codigo
        linha.marca = veiculo.marca
        linha.modelo = veiculo.modelo
        linha.ano = veiculo.ano
        linha.cor = veiculo.cor
        linha.preco = veiculo.preco
        linha.status = veiculo.status.value
        venda = veiculo.venda
        linha.cpf_comprador = venda.cpf_comprador.numero if venda else None
        linha.data_venda = venda.data_venda if venda else None
        linha.preco_venda = venda.preco_venda if venda else None
        for registro in veiculo.historico[len(linha.historico) :]:
            linha.historico.append(
                HistoricoTabela(
                    tipo=registro.tipo.value,
                    ocorrido_em=registro.ocorrido_em,
                    detalhe=registro.detalhe,
                )
            )

    @staticmethod
    def _para_dominio(linha: VeiculoTabela) -> Veiculo:
        venda = None
        if linha.cpf_comprador:
            venda = Venda(CPF(linha.cpf_comprador), linha.data_venda, linha.preco_venda)
        return Veiculo(
            id=linha.id,
            placa=Placa(linha.placa),
            marca=linha.marca,
            modelo=linha.modelo,
            ano=linha.ano,
            cor=linha.cor,
            preco=linha.preco,
            status=StatusVeiculo(linha.status),
            venda=venda,
            historico=[
                RegistroHistorico(TipoRegistro(r.tipo), r.ocorrido_em, r.detalhe)
                for r in linha.historico
            ],
        )
