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
| `app/seguridad.py` | Hash de contraseñas PBKDF2-SHA256 con sal |
| `app/errores.py` | Excepciones de negocio y mensajes de validación en español |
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

Los errores siempre responden `{"detail": "mensaje"}` (400, 401, 404, 409, 422 o 503 si la base de datos no responde).

## Reglas de negocio

- **Disponibilidad:** un vehículo está disponible si `activo` y `cantidad > 0`. Cada respuesta incluye el campo calculado `disponible`.
- **Reserva:** la fecha de retiro no puede ser anterior a hoy; valida cliente y vehículo, calcula el costo (días × precio + extras, ISV 15 %), descuenta una unidad, crea alquiler, factura con detalle y pago simulado. Si algo falla, revierte.
- **Alquiler finalizado o cancelado:** devuelve la unidad al inventario. Reactivarlo vuelve a descontarla (solo si el vehículo está activo).
- **Finalización automática:** un alquiler activo cuya fecha de devolución ya pasó se marca `finalizado` y devuelve la unidad al consultar vehículos o alquileres.
- **Cancelación:** anula los pagos del alquiler (aprobados o pendientes); si se reactiva, vuelven a `aprobado`.
- **Eliminar alquiler:** no se permite si tiene factura o pagos (409); se debe cancelar para conservar el historial contable.
- **Pagos:** si se indica `factura_id`, debe pertenecer al mismo alquiler. La suma de pagos aprobados y pendientes no puede superar el total del alquiler, y un alquiler cancelado solo admite pagos anulados.
- **Contraseñas:** se guardan con hash PBKDF2-SHA256 y sal aleatoria; nunca se devuelven. Las claves antiguas en texto plano se cifran automáticamente en el siguiente inicio de sesión.
- **Compras:** al registrarlas se suma `cantidad` al inventario del vehículo; al eliminarlas se resta.
- **Factura:** número `F-000001`, fecha, cliente, detalle, subtotal, impuesto y total.

## Datos de prueba

| Tipo | Usuario | Clave |
|---|---|---|
| Admin | `admin` | `admin123` |
| Empleado | `empleado` | `empleado123` |
| Cliente | `cliente@demo.com` | `cliente123` |
