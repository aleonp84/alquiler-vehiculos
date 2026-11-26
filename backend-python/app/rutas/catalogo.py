# Nombre: Reinaldo Ernesto Rojas Castellanos
# No. de cuenta: 20241001110

from fastapi import APIRouter

from app import servicios
from app.esquemas import Cotizar, Login

router = APIRouter()


@router.post("/login", tags=["Acceso"])
def login(datos: Login) -> dict:
    return servicios.auth.ingresar(datos)


@router.get("/vehiculos", tags=["Vehículos"])
def listar_vehiculos(marca: str | None = None, anio: int | None = None, disponibles: bool = False) -> list[dict]:
    return servicios.catalogo.vehiculos(marca, anio, disponibles)


@router.get("/extras", tags=["Extras"])
def listar_extras() -> dict:
    return {"impuesto": servicios.catalogo.tasa(), "extras": [e.a_dict() for e in servicios.catalogo.extras()]}


@router.post("/cotizacion", tags=["Alquileres"])
def cotizar(datos: Cotizar) -> dict:
    vehiculo, _, cotizacion = servicios.catalogo.cotizar(datos)
    return {"vehiculo": vehiculo.a_dict(), **cotizacion.a_dict()}
