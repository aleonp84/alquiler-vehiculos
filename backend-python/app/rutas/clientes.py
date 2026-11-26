# Nombre: Reinaldo Ernesto Rojas Castellanos
# No. de cuenta: 20241001110

from fastapi import APIRouter

from app import repositorios as repo
from app import servicios

router = APIRouter(prefix="/clientes", tags=["Clientes"])


@router.get("/{id}/alquileres")
def alquileres_de(id: int) -> list[dict]:
    repo.clientes.obtener(id)
    return servicios.alquileres.listar(cliente_id=id)


@router.get("/{id}/facturas")
def facturas_de(id: int) -> list[dict]:
    repo.clientes.obtener(id)
    return servicios.facturacion.listar(cliente_id=id)
