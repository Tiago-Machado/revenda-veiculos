from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.aplicacao.erros import PlacaJaCadastrada, VeiculoNaoEncontrado
from src.dominio.cpf import CPFInvalido
from src.dominio.placa import PlacaInvalida
from src.dominio.veiculo import DadosInvalidos, VeiculoJaVendido, VeiculoNaoVendido

CODIGOS = {
    CPFInvalido: 422,
    PlacaInvalida: 422,
    DadosInvalidos: 422,
    VeiculoNaoEncontrado: 404,
    PlacaJaCadastrada: 409,
    VeiculoJaVendido: 409,
    VeiculoNaoVendido: 409,
}


def responder(request: Request, erro: Exception) -> JSONResponse:
    return JSONResponse(status_code=CODIGOS[type(erro)], content={"detail": str(erro)})


def registrar_erros(app: FastAPI) -> None:
    for tipo in CODIGOS:
        app.add_exception_handler(tipo, responder)
