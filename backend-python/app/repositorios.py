# Nombre: Reinaldo Ernesto Rojas Castellanos
# No. de cuenta: 20241001110

from datetime import date
from functools import reduce

from httpx import HTTPError
from postgrest.exceptions import APIError

from app.db import cliente_db
from app.errores import Conflicto, ErrorNegocio, NoEncontrado, ServicioNoDisponible
from app.funcional import preparar


class Repositorio:
    def __init__(self, tabla: str, entidad: str, columnas: str = "*"):
        self._tabla = tabla
        self._entidad = entidad
        self._columnas = columnas

    @property
    def _consulta(self):
        return cliente_db().table(self._tabla)

    @staticmethod
    def _ejecutar(consulta) -> list[dict]:
        try:
            return consulta.execute().data or []
        except APIError as error:
            if error.code == "23505":
                raise Conflicto("Ya existe un registro con esos datos únicos") from error
            if error.code == "23503":
                raise Conflicto("El registro está relacionado con otros datos") from error
            if error.code == "23514":
                raise ErrorNegocio("Los datos no cumplen las reglas del sistema") from error
            raise ErrorNegocio(error.message or "Error en la base de datos") from error
        except HTTPError as error:
            raise ServicioNoDisponible("No se pudo conectar con la base de datos") from error

    def listar(self, **filtros) -> list[dict]:
        consulta = reduce(lambda c, par: c.eq(*par), filtros.items(), self._consulta.select(self._columnas))
        return self._ejecutar(consulta.order("id"))

    def buscar(self, **filtros) -> dict | None:
        return next(iter(self.listar(**filtros)), None)

    def obtener(self, id: int) -> dict:
        registro = self.buscar(id=id)
        if registro is None:
            raise NoEncontrado(f"{self._entidad} {id} no existe")
        return registro

    def crear(self, datos: dict) -> dict:
        return self._ejecutar(self._consulta.insert(preparar(datos)))[0]

    def crear_varios(self, filas: list[dict]) -> list[dict]:
        return self._ejecutar(self._consulta.insert(list(map(preparar, filas)))) if filas else []

    def actualizar(self, id: int, datos: dict) -> dict:
        cambios = preparar(datos)
        if not cambios:
            return self.obtener(id)
        filas = self._ejecutar(self._consulta.update(cambios).eq("id", id))
        if not filas:
            raise NoEncontrado(f"{self._entidad} {id} no existe")
        return self.obtener(id)

    def eliminar(self, id: int) -> dict:
        filas = self._ejecutar(self._consulta.delete().eq("id", id))
        if not filas:
            raise NoEncontrado(f"{self._entidad} {id} no existe")
        return filas[0]


class RepositorioVehiculos(Repositorio):
    def __init__(self):
        super().__init__("vehiculos", "Vehículo")

    def ajustar_inventario(self, vehiculo_id: int, delta: int) -> int:
        try:
            resultado = cliente_db().rpc("ajustar_inventario", {"p_vehiculo": vehiculo_id, "p_delta": delta}).execute()
        except APIError as error:
            raise Conflicto("No hay unidades suficientes en inventario") from error
        except HTTPError as error:
            raise ServicioNoDisponible("No se pudo conectar con la base de datos") from error
        if resultado.data is None:
            raise NoEncontrado(f"Vehículo {vehiculo_id} no existe")
        return resultado.data


class RepositorioConfiguracion(Repositorio):
    def __init__(self):
        super().__init__("configuracion", "Configuración")

    def valor(self, clave: str, defecto: str) -> str:
        fila = self._ejecutar(self._consulta.select("valor").eq("clave", clave))
        return fila[0]["valor"] if fila else defecto


class RepositorioAlquileres(Repositorio):
    def __init__(self):
        super().__init__("alquileres", "Alquiler", "*, vehiculos(marca, modelo, anio), clientes(nombre), "
                                                   "alquiler_extras(extra_id, precio_dia, extras(clave, nombre))")

    def vencidos(self, hoy: date) -> list[dict]:
        return self._ejecutar(self._consulta.select("id, vehiculo_id").eq("estado", "activo").lt("fecha_fin", hoy.isoformat()))

    def cambiar_estado_si(self, id: int, actual: str, nuevo: str) -> bool:
        return bool(self._ejecutar(self._consulta.update({"estado": nuevo}).eq("id", id).eq("estado", actual)))


class RepositorioPagos(Repositorio):
    def __init__(self):
        super().__init__("pagos", "Pago")

    def cambiar_estados(self, alquiler_id: int, actuales: list[str], nuevo: str) -> list[dict]:
        return self._ejecutar(self._consulta.update({"estado": nuevo}).eq("alquiler_id", alquiler_id).in_("estado", actuales))


usuarios = Repositorio("usuarios", "Usuario")
clientes = Repositorio("clientes", "Cliente")
vehiculos = RepositorioVehiculos()
extras = Repositorio("extras", "Extra")
configuracion = RepositorioConfiguracion()
alquileres = RepositorioAlquileres()
alquiler_extras = Repositorio("alquiler_extras", "Extra del alquiler")
facturas = Repositorio("facturas", "Factura", "*, factura_detalle(id, descripcion,cantidad, precio, importe), clientes(nombre, identidad, telefono, correo)")
detalle_factura = Repositorio("factura_detalle", "Detalle de factura")
pagos = RepositorioPagos()
compras = Repositorio("compras", "Compra", "*, vehiculos(marca, modelo, anio)")
