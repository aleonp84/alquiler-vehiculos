# Nombre: Reinaldo Ernesto Rojas Castellanos
# No. de cuenta: 20241001110

from typing import Callable

from fastapi import APIRouter

from app.esquemas import Esquema
from app.repositorios import Repositorio

identidad = lambda datos: datos


def crear_crud(prefijo: str, etiqueta: str, repositorio: Repositorio, nuevo: type[Esquema], cambios: type[Esquema],
               salida: Callable[[dict], dict] = identidad, entrada: Callable[[dict], dict] = identidad,
               con_listado: bool = True) -> APIRouter:
    router = APIRouter(prefix=prefijo, tags=[etiqueta])

    if con_listado:
        @router.get("")
        def listar() -> list[dict]:
            return list(map(salida, repositorio.listar()))

    @router.get("/{id}")
    def obtener(id: int) -> dict:
        return salida(repositorio.obtener(id))

    @router.post("", status_code=201)
    def crear(datos: nuevo) -> dict:
        return salida(repositorio.crear(entrada(datos.datos())))

    @router.put("/{id}")
    def actualizar(id: int, datos: cambios) -> dict:
        return salida(repositorio.actualizar(id, entrada(datos.datos())))

    @router.delete("/{id}")
    def eliminar(id: int) -> dict:
        return salida(repositorio.eliminar(id))

    return router
