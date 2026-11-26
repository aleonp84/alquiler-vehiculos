# Backend REST — Python / FastAPI (Integrante 1)

API JSON del sistema de alquiler de vehículos. La consumen el portal administrativo (PHP) y el portal de clientes (`cliente-js`).
Persistencia en **Supabase (PostgreSQL)**.

## Ejecutar

```powershell
cd backend-python
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # pegar la secret key de Supabase en SUPABASE_KEY
uvicorn main:app --reload
```

- API: http://127.0.0.1:8000
- Documentación interactiva (Swagger): http://127.0.0.1:8000/docs

La clave va en `SUPABASE_KEY` (Supabase → Project Settings → API Keys → **Secret key**). El archivo `.env` no se sube al repositorio.

## Estructura

| Archivo | Contenido |
|---|---|
| `main.py` | App FastAPI, CORS y manejo de errores |
| `app/modelos.py` | Clases de dominio (POO): `Entidad` → `Cuenta` → `Usuario`/`Cliente`, `Vehiculo`, `Extra`, `LineaFactura`, `Cotizacion` |
| `app/funcional.py` | Funciones puras, `lambda`, orden superior, `map`/`filter`/`reduce`, `componer` |
| `app/esquemas.py` | Validación de entrada (Pydantic) |
| `app/repositorios.py` | Acceso a Supabase: `Repositorio` genérico y subclases |
| `app/servicios.py` | Lógica de negocio: login, catálogo, reservas, facturación, inventario |
| `app/rutas/` | Endpoints; `crud.py` es una fábrica de routers CRUD (función de orden superior) |
| `sql/esquema.sql` | Tablas, función de inventario y datos iniciales |

## Endpoints

| Recurso | Rutas |
|---|---|
| Acceso | `POST /login` `{usuario, clave, tipo: "admin" \| "cliente"}` (cliente usa su correo) |
| Usuarios | `GET/POST /usuarios`, `GET/PUT/DELETE /usuarios/{id}` |
| Clientes | `GET/POST /clientes`, `GET/PUT/DELETE /clientes/{id}`, `GET /clientes/{id}/alquileres`, `GET /clientes/{id}/facturas` |
| Vehículos | `GET /vehiculos?marca=&anio=&disponibles=`, `POST /vehiculos`, `GET/PUT/DELETE /vehiculos/{id}` |
| Extras | `GET /extras` → `{impuesto, extras}`, `POST /extras`, `GET/PUT/DELETE /extras/{id}` |
| Cotización | `POST /cotizacion` `{vehiculo_id, fecha_inicio, fecha_fin, extras}` |
| Reservas | `POST /reservas` `{cliente_id, vehiculo_id, fecha_inicio, fecha_fin, extras, metodo_pago}` → factura |
| Alquileres | `GET /alquileres?estado=`, `POST /alquileres`, `GET/PUT/DELETE /alquileres/{id}` (PUT cambia `estado`) |
| Facturas | `GET /facturas`, `POST /facturas` `{alquiler_id}`, `GET/PUT/DELETE /facturas/{id}` |
| Pagos | `GET/POST /pagos`, `GET/PUT/DELETE /pagos/{id}` |
| Compras | `GET/POST /compras`, `GET/PUT/DELETE /compras/{id}` |

Los errores siempre responden `{"detail": "mensaje"}`.

## Reglas de negocio

- **Disponibilidad:** un vehículo está disponible si `activo` y `cantidad > 0`. Cada respuesta incluye el campo calculado `disponible`.
- **Reserva:** valida cliente y vehículo, calcula el costo (días × precio + extras, ISV 15 %), descuenta una unidad, crea alquiler, factura con detalle y pago simulado. Si algo falla, revierte.
- **Alquiler finalizado o cancelado:** devuelve la unidad al inventario.
- **Compras:** al registrarlas se suma `cantidad` al inventario del vehículo; al eliminarlas se resta.
- **Factura:** número `F-000001`, fecha, cliente, detalle, subtotal, impuesto y total.

## Datos de prueba

| Tipo | Usuario | Clave |
|---|---|---|
| Admin | `admin` | `admin123` |
| Empleado | `empleado` | `empleado123` |
| Cliente | `cliente@demo.com` | `cliente123` |
