# Nombre: Reinaldo Ernesto Rojas Castellanos
# No. de cuenta: 20241001110

from fastapi import APIRouter

from app import repositorios as repo
from app import servicios
from app.esquemas import (AlquilerCambios, CompraCambios, CompraNueva, FacturaCambios, FacturaNueva, PagoCambios,
                          PagoNuevo, Reserva)

router = APIRouter()


@router.post("/reservas", status_code=201, tags=["Alquileres"])
def reservar(datos: Reserva) -> dict:
    return servicios.alquileres.reservar(datos)


@router.get("/alquileres", tags=["Alquileres"])
def listar_alquileres(estado: str | None = None) -> list[dict]:
    return servicios.alquileres.listar(**({"estado": estado} if estado else {}))


@router.get("/alquileres/{id}", tags=["Alquileres"])
def obtener_alquiler(id: int) -> dict:
    return servicios.alquileres.obtener(id)


@router.post("/alquileres", status_code=201, tags=["Alquileres"])
def crear_alquiler(datos: Reserva) -> dict:
    factura = servicios.alquileres.reservar(datos)
    return {**servicios.alquileres.obtener(factura["alquiler_id"]), "factura": factura}


@router.put("/alquileres/{id}", tags=["Alquileres"])
def actualizar_alquiler(id: int, datos: AlquilerCambios) -> dict:
    return servicios.alquileres.cambiar_estado(id, datos.estado)


@router.delete("/alquileres/{id}", tags=["Alquileres"])
def eliminar_alquiler(id: int) -> dict:
    return servicios.alquileres.eliminar(id)


@router.get("/facturas", tags=["Facturas"])
def listar_facturas() -> list[dict]:
    return servicios.facturacion.listar()


@router.get("/facturas/{id}", tags=["Facturas"])
def obtener_factura(id: int) -> dict:
    return servicios.facturacion.obtener(id)


@router.post("/facturas", status_code=201, tags=["Facturas"])
def crear_factura(datos: FacturaNueva) -> dict:
    return servicios.facturacion.emitir_para_alquiler(datos.alquiler_id, servicios.catalogo.tasa())


@router.put("/facturas/{id}", tags=["Facturas"])
def actualizar_factura(id: int, datos: FacturaCambios) -> dict:
    repo.facturas.actualizar(id, datos.datos())
    return servicios.facturacion.obtener(id)


@router.delete("/facturas/{id}", tags=["Facturas"])
def eliminar_factura(id: int) -> dict:
    factura = servicios.facturacion.obtener(id)
    repo.facturas.eliminar(id)
    return factura


@router.get("/compras", tags=["Compras"])
def listar_compras() -> list[dict]:
    return servicios.inventario.listar()


@router.get("/compras/{id}", tags=["Compras"])
def obtener_compra(id: int) -> dict:
    return servicios.inventario.obtener(id)


@router.post("/compras", status_code=201, tags=["Compras"])
def registrar_compra(datos: CompraNueva) -> dict:
    return servicios.inventario.registrar_compra(datos.datos())


@router.put("/compras/{id}", tags=["Compras"])
def actualizar_compra(id: int, datos: CompraCambios) -> dict:
    return servicios.inventario.actualizar(id, datos.datos())


@router.delete("/compras/{id}", tags=["Compras"])
def eliminar_compra(id: int) -> dict:
    return servicios.inventario.eliminar(id)


@router.get("/pagos", tags=["Pagos"])
def listar_pagos() -> list[dict]:
    return servicios.pagos.listar()


@router.get("/pagos/{id}", tags=["Pagos"])
def obtener_pago(id: int) -> dict:
    return servicios.pagos.obtener(id)


@router.post("/pagos", status_code=201, tags=["Pagos"])
def crear_pago(datos: PagoNuevo) -> dict:
    return servicios.pagos.crear(datos.datos())


@router.put("/pagos/{id}", tags=["Pagos"])
def actualizar_pago(id: int, datos: PagoCambios) -> dict:
    return servicios.pagos.actualizar(id, datos.datos())


@router.delete("/pagos/{id}", tags=["Pagos"])
def eliminar_pago(id: int) -> dict:
    return servicios.pagos.eliminar(id)
