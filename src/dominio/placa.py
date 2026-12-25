import re
from dataclasses import dataclass


class PlacaInvalida(ValueError):
    pass


@dataclass(frozen=True)
class Placa:
    codigo: str

    def __post_init__(self):
        codigo = self.codigo.replace("-", "").strip().upper()
        if not re.fullmatch(r"[A-Z]{3}[0-9][A-Z0-9][0-9]{2}", codigo):
            raise PlacaInvalida("Placa inválida")
        object.__setattr__(self, "codigo", codigo)
