# Nombre: Reinaldo Ernesto Rojas Castellanos
# No. de cuenta: 20241001110


class ErrorNegocio(Exception):
    codigo = 400

    def __init__(self, mensaje: str):
        super().__init__(mensaje)
        self.mensaje = mensaje


class NoEncontrado(ErrorNegocio):
    codigo = 404


class NoAutorizado(ErrorNegocio):
    codigo = 401


class Conflicto(ErrorNegocio):
    codigo = 409
