import pytest

from src.dominio.cpf import CPF, CPFInvalido


def test_aceita_cpf_valido_e_guarda_so_os_numeros():
    assert CPF("529.982.247-25").numero == "52998224725"


def test_mascara_o_cpf():
    assert CPF("52998224725").mascarado == "***.982.247-**"


@pytest.mark.parametrize("numero", ["", "123", "111.111.111-11", "529.982.247-26"])
def test_recusa_cpf_invalido(numero):
    with pytest.raises(CPFInvalido):
        CPF(numero)
