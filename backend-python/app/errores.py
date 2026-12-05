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


class ServicioNoDisponible(ErrorNegocio):
    codigo = 503


TRADUCCIONES = {
    "missing": lambda c: "es obligatorio",
    "string_too_short": lambda c: f"debe tener al menos {c['min_length']} caracteres",
    "string_type": lambda c: "debe ser texto",
    "int_parsing": lambda c: "debe ser un número entero",
    "int_type": lambda c: "debe ser un número entero",
    "float_parsing": lambda c: "debe ser un número",
    "float_type": lambda c: "debe ser un número",
    "bool_parsing": lambda c: "debe ser verdadero o falso",
    "greater_than": lambda c: f"debe ser mayor que {c['gt']}",
    "greater_than_equal": lambda c: f"debe ser mayor o igual que {c['ge']}",
    "less_than_equal": lambda c: f"debe ser menor o igual que {c['le']}",
    "literal_error": lambda c: f"debe ser uno de: {c['expected']}",
    "date_from_datetime_parsing": lambda c: "fecha inválida (use AAAA-MM-DD)",
    "date_parsing": lambda c: "fecha inválida (use AAAA-MM-DD)",
    "list_type": lambda c: "debe ser una lista",
    "value_error": lambda c: str(c["error"]) if "error" in c else "formato no válido",
    "json_invalid": lambda c: "JSON mal formado",
}


def describir(error: dict) -> str:
    campo = "" if error["type"] == "json_invalid" else ".".join(map(str, error["loc"][1:]))
    traducir = TRADUCCIONES.get(error["type"])
    mensaje = traducir(error.get("ctx") or {}) if traducir else error["msg"]
    return f"{campo}: {mensaje}" if campo else mensaje
