# Nombre: Reinaldo Ernesto Rojas Castellanos
# No. de cuenta: 20241001110

from datetime import date
from functools import reduce
from typing import Any, Callable, Iterable

Predicado = Callable[[dict], bool]

redondear = lambda numero: round(float(numero) + 1e-9, 2)


def componer(*funciones: Callable) -> Callable:
    return lambda valor: reduce(lambda acumulado, f: f(acumulado), funciones, valor)


def dias_entre(inicio: date, fin: date) -> int:
    return max(1, (fin - inicio).days)


def sumar(campo: str, elementos: Iterable[dict]) -> float:
    return redondear(reduce(lambda total, e: total + float(e[campo]), elementos, 0))


def por_campo(campo: str, valor: Any) -> Predicado:
    return lambda elemento: valor in (None, "") or str(elemento.get(campo)).lower() == str(valor).lower()


def solo_disponibles(activar: bool) -> Predicado:
    return lambda vehiculo: not activar or vehiculo.get("disponible", False)


def cumple_todos(*criterios: Predicado) -> Predicado:
    return lambda elemento: all(map(lambda criterio: criterio(elemento), criterios))


def filtrar_vehiculos(vehiculos: list[dict], marca: str | None = None, anio: int | None = None,
                      disponibles: bool = False) -> list[dict]:
    criterio = cumple_todos(por_campo("marca", marca), por_campo("anio", anio), solo_disponibles(disponibles))
    return list(filter(criterio, vehiculos))


def sin_campos(*campos: str) -> Callable[[dict], dict]:
    return lambda datos: {k: v for k, v in datos.items() if k not in campos}


def sin_nulos(datos: dict) -> dict:
    return {k: v for k, v in datos.items() if v is not None}


def serializable(datos: dict) -> dict:
    return {k: (v.isoformat() if isinstance(v, date) else v) for k, v in datos.items()}


preparar = componer(sin_nulos, serializable)


def indexar(campo: str, elementos: Iterable[dict]) -> dict:
    return reduce(lambda indice, e: {**indice, e[campo]: e}, elementos, {})
