# Diagrama de clases

Diagramas de las clases de los tres módulos del sistema de alquiler de vehículos. GitHub dibuja los bloques `mermaid` automáticamente; las mismas imágenes están en [`img/`](img/).

## Backend REST (Python / FastAPI) — `backend-python/`

Las clases de dominio usan herencia (`Entidad` → `Cuenta` → `Usuario` y `Cliente`), los servicios se componen entre sí (`ServicioAlquileres` usa `ServicioCatalogo` y `ServicioFacturacion`) y `Repositorio` concentra el acceso a Supabase.

```mermaid
classDiagram
    direction TB
    class Entidad {
        +id: int
        +desde_dict(datos)$
        +a_dict() dict
    }
    class Cuenta {
        +nombre: str
        -clave: str
        +activo: bool
        +verificar_clave(clave) bool
        +publico() dict
    }
    class Usuario {
        +usuario: str
        +rol: str
        +publico() dict
    }
    class Cliente {
        +identidad: str
        +telefono: str
        +correo: str
        +publico() dict
        +datos_factura() dict
    }
    class Vehiculo {
        +marca: str
        +modelo: str
        +anio: int
        +tipo: str
        +precio_dia: float
        +cantidad: int
        +activo: bool
        +disponible: bool
        +nombre: str
        +a_dict() dict
    }
    class Extra {
        +clave: str
        +nombre: str
        +precio_dia: float
    }
    class LineaFactura {
        +descripcion: str
        +cantidad: int
        +precio: float
        +importe: float
        +a_dict() dict
    }
    class Cotizacion {
        +dias: int
        +tasa: float
        +lineas: list
        +subtotal: float
        +impuesto: float
        +total: float
        +a_dict() dict
    }
    class Repositorio {
        #tabla: str
        #entidad: str
        #columnas: str
        +listar(filtros) list
        +buscar(filtros) dict
        +obtener(id) dict
        +crear(datos) dict
        +crear_varios(filas) list
        +actualizar(id, datos) dict
        +eliminar(id) dict
    }
    class RepositorioVehiculos {
        +ajustar_inventario(vehiculo_id, delta) int
    }
    class RepositorioConfiguracion {
        +valor(clave, defecto) str
    }
    class RepositorioAlquileres {
        +vencidos(hoy) list
        +cambiar_estado_si(id, actual, nuevo) bool
    }
    class RepositorioPagos {
        +cambiar_estados(alquiler_id, actuales, nuevo) list
    }
    class ServicioPagos {
        +saldo(alquiler, excluir) float
        +crear(datos) dict
        +actualizar(id, datos) dict
        +eliminar(id) dict
    }
    class ServicioAuth {
        +ingresar(datos) dict
    }
    class ServicioCatalogo {
        +tasa() float
        +extras() list
        +vehiculos(marca, anio, disponibles) list
        +vehiculo(id) Vehiculo
        +cotizar(datos) Cotizacion
    }
    class ServicioFacturacion {
        +emitir(alquiler_id, cliente_id, cotizacion) dict
        +emitir_para_alquiler(alquiler_id, tasa) dict
        +obtener(id) dict
        +listar(filtros) list
    }
    class ServicioAlquileres {
        #catalogo: ServicioCatalogo
        #facturacion: ServicioFacturacion
        +listar(filtros) list
        +reservar(datos) dict
        +cambiar_estado(id, estado) dict
        +eliminar(id) dict
    }
    class ServicioInventario {
        +listar(filtros) list
        +registrar_compra(datos) dict
        +actualizar(id, datos) dict
        +eliminar(id) dict
    }
    class Configuracion {
        -url: str
        -clave: str
        -origenes: list
    }
    class ErrorNegocio {
        +codigo = 400
        +mensaje: str
    }
    class NoEncontrado {
        +codigo = 404
    }
    class NoAutorizado {
        +codigo = 401
    }
    class Conflicto {
        +codigo = 409
    }
    class ServicioNoDisponible {
        +codigo = 503
    }
    Entidad <|-- Cuenta
    Cuenta <|-- Usuario
    Cuenta <|-- Cliente
    Entidad <|-- Vehiculo
    Entidad <|-- Extra
    Cotizacion *-- LineaFactura
    Repositorio <|-- RepositorioVehiculos
    Repositorio <|-- RepositorioConfiguracion
    Repositorio <|-- RepositorioAlquileres
    Repositorio <|-- RepositorioPagos
    ServicioPagos ..> RepositorioPagos
    ServicioAlquileres o-- ServicioCatalogo
    ServicioAlquileres o-- ServicioFacturacion
    ServicioCatalogo ..> Cotizacion : crea
    ServicioCatalogo ..> Repositorio : usa
    ServicioAuth ..> Usuario
    ServicioAuth ..> Cliente
    ServicioInventario ..> RepositorioVehiculos
    Repositorio ..> Configuracion : conexión Supabase
    ErrorNegocio <|-- NoEncontrado
    ErrorNegocio <|-- NoAutorizado
    ErrorNegocio <|-- Conflicto
    ErrorNegocio <|-- ServicioNoDisponible
```

![Diagrama de clases del backend](img/backend.png)

| Archivo | Clases |
| --- | --- |
| `app/modelos.py` | `Entidad`, `Cuenta`, `Usuario`, `Cliente`, `Vehiculo`, `Extra`, `LineaFactura`, `Cotizacion` |
| `app/repositorios.py` | `Repositorio`, `RepositorioVehiculos`, `RepositorioConfiguracion`, `RepositorioAlquileres`, `RepositorioPagos` |
| `app/servicios.py` | `ServicioAuth`, `ServicioCatalogo`, `ServicioFacturacion`, `ServicioAlquileres`, `ServicioInventario`, `ServicioPagos`; función `finalizar_vencidos` |
| `app/errores.py` | `ErrorNegocio`, `NoEncontrado`, `NoAutorizado`, `Conflicto`, `ServicioNoDisponible`; traducción de mensajes de validación |
| `app/seguridad.py` | Funciones `cifrar`, `verificar`, `cifrar_clave` (hash PBKDF2-SHA256 de contraseñas) |
| `app/config.py` | `Configuracion` |
| `app/esquemas.py` | Esquemas de validación de Pydantic (`Login`, `Reserva`, `VehiculoNuevo`, etc.) |

## Portal administrativo (PHP) — `portal-php/`

`RecursoService` y `AuthService` se componen con `ApiClient`, que es el único punto que habla con la API.

```mermaid
classDiagram
    direction LR
    class ApiClient {
        -baseUrl: string
        +request(method, path, body) mixed
    }
    class ApiException {
        +getMessage() string
        +getCode() int
    }
    class RecursoService {
        -api: ApiClient
        -recurso: string
        +listar(filtros) array
        +obtener(id) Entidad
        +crear(datos) Entidad
        +actualizar(id, datos) void
        +eliminar(id) void
    }
    class AuthService {
        -api: ApiClient
        +ingresar(usuario, clave) array
    }
    class Entidad {
        -datos: array
        +id() int
        +get(campo, default) mixed
        +toArray() array
    }
    class RuntimeException
    RuntimeException <|-- ApiException
    RecursoService o-- ApiClient : composición
    AuthService o-- ApiClient : composición
    RecursoService ..> Entidad : crea
    ApiClient ..> ApiException : lanza
```

![Diagrama de clases del portal PHP](img/php.png)

## Portal del cliente (JavaScript) — `cliente-js/`

`Vehiculo`, `Extra` y `Factura` heredan de `Entidad`; `App` es el controlador y se compone de `ApiCliente`, `Sesion` y `Calculadora`; `Vistas` agrupa funciones puras que devuelven HTML.

```mermaid
classDiagram
    direction LR
    class Entidad {
        +constructor(datos)
    }
    class Vehiculo {
        +nombre
        +motivoNoDisponible
    }
    class Extra {
        +etiqueta
    }
    class Factura {
        +alquilerId
    }
    class Calculadora {
        -tasa
        -extras
        +extras
        +porcentaje
        -linea(descripcion, cantidad, precio)
        +calcular(vehiculo, dias, claves)
    }
    class Sesion {
        -clave
        -cliente
        +cliente
        +activa
        +iniciar(cliente)
        +cerrar()
    }
    class ApiCliente {
        -base
        -solicitar(metodo, ruta, datos)
        +ingresar(correo, clave)
        +registrar(datos)
        +vehiculos()
        +calculadora()
        +reservar(datos)
        +factura(id)
        +facturasDe(clienteId)
        +alquileresDe(clienteId)
    }
    class ErrorApi
    class Error
    class App {
        -api
        -sesion
        -vehiculos
        -calculadora
        -filtros
        +mostrar()
        +iniciar()
    }
    class Vistas {
        <<objeto de funciones puras>>
        +catalogo(vehiculos, filtros, visibles)
        +calculadora(vehiculos, extras, seleccionado)
        +reserva(vehiculo, extras, marcados, dias)
        +factura(factura, porcentaje)
        +reservas(alquileres, facturas)
    }
    Entidad <|-- Vehiculo
    Entidad <|-- Extra
    Entidad <|-- Factura
    Error <|-- ErrorApi
    Calculadora o-- Extra
    App o-- ApiCliente
    App o-- Sesion
    App o-- Calculadora
    App ..> Vistas : dibuja con
    ApiCliente ..> Vehiculo : crea
    ApiCliente ..> Factura : crea
    ApiCliente ..> ErrorApi : lanza
```

![Diagrama de clases del portal JavaScript](img/js.png)
