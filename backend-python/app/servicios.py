# Nombre: Reinaldo Ernesto Rojas Castellanos
# No. de cuenta: 20241001110

from datetime import date

from app import repositorios as repo
from app.errores import Conflicto, ErrorNegocio, NoAutorizado
from app.esquemas import Cotizar, Login, Reserva
from app.funcional import dias_entre, filtrar_vehiculos, indexar, redondear, sin_campos, sumar
from app.modelos import Cliente, Cotizacion, Extra, LineaFactura, Usuario, Vehiculo
from app.seguridad import cifrar, esta_cifrada

ocultar_clave = sin_campos("clave")
PAGOS_VIGENTES = ["aprobado", "pendiente"]


def finalizar_vencidos() -> int:
    finalizados = [a for a in repo.alquileres.vencidos(date.today())
                   if repo.alquileres.cambiar_estado_si(a["id"], "activo", "finalizado")]
    list(map(lambda a: repo.vehiculos.ajustar_inventario(a["vehiculo_id"], 1), finalizados))
    return len(finalizados)


def nombre_vehiculo(datos: dict | None) -> str:
    return f"{datos['marca']} {datos['modelo']} {datos['anio']}" if datos else ""


def formato_alquiler(fila: dict) -> dict:
    return {
        **sin_campos("vehiculos", "clientes", "alquiler_extras")(fila),
        "vehiculo": nombre_vehiculo(fila.get("vehiculos")),
        "cliente": (fila.get("clientes") or {}).get("nombre", ""),
        "extras": [{"clave": e["extras"]["clave"], "nombre": e["extras"]["nombre"], "precio_dia": e["precio_dia"]}
                   for e in fila.get("alquiler_extras") or []],
    }


def formato_factura(fila: dict) -> dict:
    detalle = sorted(fila.get("factura_detalle") or [], key=lambda linea: linea["id"])
    return {
        **sin_campos("factura_detalle", "clientes")(fila),
        "detalle": list(map(sin_campos("id"), detalle)),
        "datos_cliente": fila.get("clientes") or {},
    }


def formato_compra(fila: dict) -> dict:
    return {
        **sin_campos("vehiculos")(fila),
        "vehiculo": nombre_vehiculo(fila.get("vehiculos")),
        "total": redondear(fila["cantidad"] * float(fila["costo_unitario"])),
    }


class ServicioAuth:
    def ingresar(self, datos: Login) -> dict:
        if datos.tipo == "admin":
            repositorio, clase = repo.usuarios, Usuario
            fila = repositorio.buscar(usuario=datos.usuario.strip())
        else:
            repositorio, clase = repo.clientes, Cliente
            fila = repositorio.buscar(correo=datos.usuario.strip().lower())
        cuenta = clase.desde_dict(fila) if fila else None
        if cuenta is None or not cuenta.verificar_clave(datos.clave):
            raise NoAutorizado("Usuario o contraseña incorrectos")
        if not esta_cifrada(cuenta.clave):
            repositorio.actualizar(cuenta.id, {"clave": cifrar(datos.clave)})
        return cuenta.publico()


class ServicioCatalogo:
    def tasa(self) -> float:
        return float(repo.configuracion.valor("impuesto", "0.15"))

    def extras(self) -> list[Extra]:
        return list(map(Extra.desde_dict, repo.extras.listar()))

    def vehiculos(self, marca: str | None = None, anio: int | None = None, disponibles: bool = False) -> list[dict]:
        finalizar_vencidos()
        todos = [Vehiculo.desde_dict(fila).a_dict() for fila in repo.vehiculos.listar()]
        return filtrar_vehiculos(todos, marca, anio, disponibles)

    def vehiculo(self, id: int) -> Vehiculo:
        finalizar_vencidos()
        return Vehiculo.desde_dict(repo.vehiculos.obtener(id))

    def extras_elegidos(self, claves: list[str]) -> list[Extra]:
        catalogo = indexar("clave", [e.a_dict() for e in self.extras()])
        desconocidas = [c for c in claves if c not in catalogo]
        if desconocidas:
            raise ErrorNegocio("Extras no válidos: " + ", ".join(desconocidas))
        return [Extra.desde_dict(catalogo[c]) for c in dict.fromkeys(claves)]

    def cotizar(self, datos: Cotizar) -> tuple[Vehiculo, list[Extra], Cotizacion]:
        vehiculo = self.vehiculo(datos.vehiculo_id)
        elegidos = self.extras_elegidos(datos.extras)
        dias = dias_entre(datos.fecha_inicio, datos.fecha_fin)
        lineas = [LineaFactura("Alquiler " + vehiculo.nombre, dias, float(vehiculo.precio_dia))]
        lineas += [LineaFactura(e.nombre, dias, float(e.precio_dia)) for e in elegidos]
        return vehiculo, elegidos, Cotizacion(dias, self.tasa(), lineas)


class ServicioFacturacion:
    def emitir(self, alquiler_id: int, cliente_id: int, cotizacion: Cotizacion) -> dict:
        if repo.facturas.buscar(alquiler_id=alquiler_id):
            raise Conflicto("El alquiler ya tiene factura")
        factura = repo.facturas.crear({
            "alquiler_id": alquiler_id, "cliente_id": cliente_id,
            "subtotal": cotizacion.subtotal, "impuesto": cotizacion.impuesto, "total": cotizacion.total,
        })
        repo.detalle_factura.crear_varios([{**linea.a_dict(), "factura_id": factura["id"]} for linea in cotizacion.lineas])
        return self.obtener(factura["id"])

    def emitir_para_alquiler(self, alquiler_id: int, tasa: float) -> dict:
        alquiler = formato_alquiler(repo.alquileres.obtener(alquiler_id))
        lineas = [LineaFactura("Alquiler " + alquiler["vehiculo"], alquiler["dias"], float(alquiler["precio_dia"]))]
        lineas += [LineaFactura(e["nombre"], alquiler["dias"], float(e["precio_dia"])) for e in alquiler["extras"]]
        return self.emitir(alquiler_id, alquiler["cliente_id"], Cotizacion(alquiler["dias"], tasa, lineas))

    def obtener(self, id: int) -> dict:
        return formato_factura(repo.facturas.obtener(id))

    def listar(self, **filtros) -> list[dict]:
        return list(map(formato_factura, repo.facturas.listar(**filtros)))


class ServicioAlquileres:
    ACTIVO = "activo"
    CANCELADO = "cancelado"

    def __init__(self, catalogo: ServicioCatalogo, facturacion: ServicioFacturacion):
        self._catalogo = catalogo
        self._facturacion = facturacion

    def listar(self, **filtros) -> list[dict]:
        finalizar_vencidos()
        return list(map(formato_alquiler, repo.alquileres.listar(**filtros)))

    def obtener(self, id: int) -> dict:
        finalizar_vencidos()
        return formato_alquiler(repo.alquileres.obtener(id))

    def reservar(self, datos: Reserva) -> dict:
        cliente = Cliente.desde_dict(repo.clientes.obtener(datos.cliente_id))
        if not cliente.activo:
            raise ErrorNegocio("La cuenta del cliente está inactiva")
        vehiculo, elegidos, cotizacion = self._catalogo.cotizar(datos)
        if not vehiculo.disponible:
            raise Conflicto(f"{vehiculo.nombre} no está disponible para alquiler")
        repo.vehiculos.ajustar_inventario(vehiculo.id, -1)
        alquiler = None
        try:
            alquiler = repo.alquileres.crear({
                "cliente_id": cliente.id, "vehiculo_id": vehiculo.id,
                "fecha_inicio": datos.fecha_inicio, "fecha_fin": datos.fecha_fin,
                "dias": cotizacion.dias, "precio_dia": vehiculo.precio_dia, "total": cotizacion.total,
            })
            repo.alquiler_extras.crear_varios(
                [{"alquiler_id": alquiler["id"], "extra_id": e.id, "precio_dia": e.precio_dia} for e in elegidos])
            factura = self._facturacion.emitir(alquiler["id"], cliente.id, cotizacion)
            repo.pagos.crear({"alquiler_id": alquiler["id"], "factura_id": factura["id"],
                              "monto": cotizacion.total, "metodo": datos.metodo_pago})
            return factura
        except Exception:
            try:
                if alquiler:
                    repo.alquileres.eliminar(alquiler["id"])
            finally:
                repo.vehiculos.ajustar_inventario(vehiculo.id, 1)
            raise

    def cambiar_estado(self, id: int, estado: str | None) -> dict:
        actual = repo.alquileres.obtener(id)
        if estado and estado != actual["estado"]:
            if estado == self.ACTIVO and not self._catalogo.vehiculo(actual["vehiculo_id"]).activo:
                raise Conflicto("El vehículo está fuera de servicio; no se puede reactivar el alquiler")
            if estado == self.ACTIVO:
                repo.vehiculos.ajustar_inventario(actual["vehiculo_id"], -1)
            if not repo.alquileres.cambiar_estado_si(id, actual["estado"], estado):
                if estado == self.ACTIVO:
                    repo.vehiculos.ajustar_inventario(actual["vehiculo_id"], 1)
                raise Conflicto("El alquiler cambió mientras se editaba; vuelva a intentarlo")
            if actual["estado"] == self.ACTIVO:
                repo.vehiculos.ajustar_inventario(actual["vehiculo_id"], 1)
            if estado == self.CANCELADO:
                repo.pagos.cambiar_estados(id, PAGOS_VIGENTES, "anulado")
            elif actual["estado"] == self.CANCELADO:
                repo.pagos.cambiar_estados(id, ["anulado"], "aprobado")
        return self.obtener(id)

    def eliminar(self, id: int) -> dict:
        actual = repo.alquileres.obtener(id)
        if repo.facturas.buscar(alquiler_id=id) or repo.pagos.buscar(alquiler_id=id):
            raise Conflicto("El alquiler tiene factura o pagos registrados; cancélelo en lugar de eliminarlo")
        repo.alquileres.eliminar(id)
        if actual["estado"] == self.ACTIVO:
            repo.vehiculos.ajustar_inventario(actual["vehiculo_id"], 1)
        return formato_alquiler(actual)


class ServicioInventario:
    def listar(self, **filtros) -> list[dict]:
        return list(map(formato_compra, repo.compras.listar(**filtros)))

    def obtener(self, id: int) -> dict:
        return formato_compra(repo.compras.obtener(id))

    def registrar_compra(self, datos: dict) -> dict:
        repo.vehiculos.obtener(datos["vehiculo_id"])
        compra = repo.compras.crear(datos)
        repo.vehiculos.ajustar_inventario(datos["vehiculo_id"], datos["cantidad"])
        return self.obtener(compra["id"])

    def actualizar(self, id: int, datos: dict) -> dict:
        repo.compras.actualizar(id, datos)
        return self.obtener(id)

    def eliminar(self, id: int) -> dict:
        compra = repo.compras.obtener(id)
        repo.vehiculos.ajustar_inventario(compra["vehiculo_id"], -compra["cantidad"])
        try:
            repo.compras.eliminar(id)
        except Exception:
            repo.vehiculos.ajustar_inventario(compra["vehiculo_id"], compra["cantidad"])
            raise
        return formato_compra(compra)


class ServicioPagos:
    ANULADO = "anulado"

    def listar(self) -> list[dict]:
        return repo.pagos.listar()

    def obtener(self, id: int) -> dict:
        return repo.pagos.obtener(id)

    def saldo(self, alquiler: dict, excluir: int | None = None) -> float:
        vigentes = [p for p in repo.pagos.listar(alquiler_id=alquiler["id"])
                    if p["estado"] in PAGOS_VIGENTES and p["id"] != excluir]
        return redondear(float(alquiler["total"]) - sumar("monto", vigentes))

    def _validar(self, alquiler: dict, monto: float, estado: str, excluir: int | None = None) -> None:
        if estado == self.ANULADO:
            return
        if alquiler["estado"] == ServicioAlquileres.CANCELADO:
            raise ErrorNegocio("El alquiler está cancelado; sus pagos solo pueden quedar anulados")
        saldo = self.saldo(alquiler, excluir)
        if redondear(monto) > saldo:
            raise ErrorNegocio(f"El monto supera el saldo pendiente del alquiler (L {saldo:,.2f})")

    def crear(self, datos: dict) -> dict:
        alquiler = repo.alquileres.obtener(datos["alquiler_id"])
        if datos.get("factura_id") is not None:
            if repo.facturas.obtener(datos["factura_id"])["alquiler_id"] != alquiler["id"]:
                raise ErrorNegocio("La factura no pertenece a ese alquiler")
        self._validar(alquiler, datos["monto"], datos.get("estado", "aprobado"))
        return repo.pagos.crear(datos)

    def actualizar(self, id: int, datos: dict) -> dict:
        nuevo = {**self.obtener(id), **datos}
        self._validar(repo.alquileres.obtener(nuevo["alquiler_id"]), float(nuevo["monto"]), nuevo["estado"], excluir=id)
        return repo.pagos.actualizar(id, datos)

    def eliminar(self, id: int) -> dict:
        return repo.pagos.eliminar(id)


auth = ServicioAuth()
catalogo = ServicioCatalogo()
facturacion = ServicioFacturacion()
alquileres = ServicioAlquileres(catalogo, facturacion)
inventario = ServicioInventario()
pagos = ServicioPagos()
