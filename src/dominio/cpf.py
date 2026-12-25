from dataclasses import dataclass


class CPFInvalido(ValueError):
    pass


@dataclass(frozen=True)
class CPF:
    numero: str

    def __post_init__(self):
        digitos = self.numero.replace(".", "").replace("-", "").strip()
        if not self._valido(digitos):
            raise CPFInvalido("CPF inválido")
        object.__setattr__(self, "numero", digitos)

    @staticmethod
    def _valido(digitos: str) -> bool:
        if len(digitos) != 11 or not (digitos.isascii() and digitos.isdigit()):
            return False
        if digitos == digitos[0] * 11:
            return False
        for posicao in (9, 10):
            soma = sum(int(digitos[i]) * (posicao + 1 - i) for i in range(posicao))
            if int(digitos[posicao]) != soma * 10 % 11 % 10:
                return False
        return True

    @property
    def mascarado(self) -> str:
        return f"***.{self.numero[3:6]}.{self.numero[6:9]}-**"
