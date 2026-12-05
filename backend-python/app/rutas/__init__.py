# Nombre: Reinaldo Ernesto Rojas Castellanos
# No. de cuenta: 20241001110

from app import repositorios as repo
from app.esquemas import (ClienteCambios, ClienteNuevo, ExtraCambios, ExtraNuevo, PagoCambios, PagoNuevo,
                          UsuarioCambios, UsuarioNuevo, VehiculoCambios, VehiculoNuevo)
from app.funcional import componer
from app.modelos import Vehiculo
from app.rutas import catalogo, clientes, operaciones
from app.rutas.crud import crear_crud
from app.seguridad import cifrar_clave
from app.servicios import ocultar_clave, validar_pago


def normalizar_correo(datos: dict) -> dict:
    return {**datos, "correo": datos["correo"].strip().lower()} if datos.get("correo") else datos


routers = [
    catalogo.router,
    clientes.router,
    operaciones.router,
    crear_crud("/usuarios", "Usuarios", repo.usuarios, UsuarioNuevo, UsuarioCambios,
               salida=ocultar_clave, entrada=cifrar_clave),
    crear_crud("/clientes", "Clientes", repo.clientes, ClienteNuevo, ClienteCambios,
               salida=ocultar_clave, entrada=componer(normalizar_correo, cifrar_clave)),
    crear_crud("/vehiculos", "Vehículos", repo.vehiculos, VehiculoNuevo, VehiculoCambios,
               salida=componer(Vehiculo.desde_dict, Vehiculo.a_dict), con_listado=False),
    crear_crud("/extras", "Extras", repo.extras, ExtraNuevo, ExtraCambios, con_listado=False),
    crear_crud("/pagos", "Pagos", repo.pagos, PagoNuevo, PagoCambios, entrada=validar_pago),
]
