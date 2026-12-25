import pytest

from src.dominio.placa import Placa, PlacaInvalida


@pytest.mark.parametrize("codigo", ["abc-1234", "ABC1D23"])
def test_aceita_placa_antiga_e_mercosul(codigo):
    assert len(Placa(codigo).codigo) == 7


@pytest.mark.parametrize("codigo", ["", "AB12345", "ABCD123"])
def test_recusa_placa_invalida(codigo):
    with pytest.raises(PlacaInvalida):
        Placa(codigo)
