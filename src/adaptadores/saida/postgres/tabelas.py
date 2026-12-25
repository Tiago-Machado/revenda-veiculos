from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Index, Numeric, String, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class HistoricoTabela(Base):
    __tablename__ = "historico_veiculos"

    id: Mapped[int] = mapped_column(primary_key=True)
    veiculo_id: Mapped[UUID] = mapped_column(ForeignKey("veiculos.id"), index=True)
    tipo: Mapped[str] = mapped_column(String(20))
    ocorrido_em: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    detalhe: Mapped[str | None] = mapped_column(String(200))


class VeiculoTabela(Base):
    __tablename__ = "veiculos"
    __table_args__ = (
        Index(
            "uq_placa_a_venda",
            "placa",
            unique=True,
            postgresql_where=text("status = 'A_VENDA'"),
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    placa: Mapped[str] = mapped_column(String(7), index=True)
    marca: Mapped[str] = mapped_column(String(60))
    modelo: Mapped[str] = mapped_column(String(60))
    ano: Mapped[int]
    cor: Mapped[str] = mapped_column(String(30))
    preco: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    status: Mapped[str] = mapped_column(String(10), index=True)
    cpf_comprador: Mapped[str | None] = mapped_column(String(11))
    data_venda: Mapped[date | None]
    preco_venda: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    historico: Mapped[list[HistoricoTabela]] = relationship(
        order_by=HistoricoTabela.id, lazy="selectin", cascade="all, delete-orphan"
    )
