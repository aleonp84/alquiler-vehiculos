# RentaCar: sistema de alquiler de vehículos

Proyecto final de Paradigmas de Programación. Aplicación cliente-servidor con un backend REST en Python que consumen dos portales independientes.

| Módulo | Carpeta | Tecnología | Dirección local |
| --- | --- | --- | --- |
| Backend REST | [`backend-python/`](backend-python/) | Python, FastAPI, Supabase (PostgreSQL) | http://127.0.0.1:8000 |
| Portal administrativo | [`portal-php/`](portal-php/) | PHP 8 | http://127.0.0.1:8080 |
| Portal del cliente | [`cliente-js/`](cliente-js/) | JavaScript, HTML y CSS | http://127.0.0.1:5500 |

Los portales nunca acceden a la base de datos: todo pasa por la API en formato JSON.

## Documentación

- [Diagrama de clases](docs/diagrama-clases.md)
- [Diagrama de base de datos](docs/diagrama-base-datos.md)
- [Manual de usuario](docs/manual-usuario.md)
- Endpoints y reglas de negocio: [`backend-python/README.md`](backend-python/README.md) y la documentación interactiva en http://127.0.0.1:8000/docs

## Cómo ejecutar

**Forma rápida (Windows):** con Python y PHP instalados y el archivo `backend-python/.env` creado, haga doble clic en `iniciar.bat`. La primera vez instala las dependencias; luego abre los tres servidores y los portales en el navegador. Para encender cada parte por separado use `1-backend.bat`, `2-portal-administrativo.bat` y `3-portal-cliente.bat` (el backend primero).

Cada parte va en su propia terminal y las tres deben quedar abiertas. Encienda primero el backend, porque los portales dependen de él.

### 1. Backend

```bash
cd backend-python
py -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
cp .env.example .env
```

Abra `.env` y pegue la **Secret key** del proyecto de Supabase en `SUPABASE_KEY` (Supabase → Project Settings → API Keys). Ese archivo no se sube a GitHub. Luego:

```bash
.venv/Scripts/python.exe -m uvicorn main:app --reload
```

Compruebe que http://127.0.0.1:8000/vehiculos devuelve la lista de vehículos.

### 2. Portal del cliente

```bash
cd cliente-js
py -m http.server 5500
```

### 3. Portal administrativo

Desde la carpeta raíz del repositorio:

```bash
php -S 127.0.0.1:8080 -t portal-php
```

En Windows, en PowerShell use `.\.venv\Scripts\python.exe` y `copy .env.example .env`. Si `py` no existe, use `python`.

## Datos de prueba

Con el backend encendido, desde `backend-python/` ejecute:

```bash
.venv/Scripts/python.exe poblar_datos.py
```

Crea usuarios, clientes (clave `cliente123`), compras de inventario y reservas con distintos estados y métodos de pago. Se puede ejecutar varias veces: lo que ya existe se omite.

## Cuentas de prueba

| Portal | Usuario | Clave |
| --- | --- | --- |
| Cliente | `cliente@demo.com` | `cliente123` |
| Administrativo (admin) | `admin` | `admin123` |
| Administrativo (empleado) | `empleado` | `empleado123` |

## Paradigmas aplicados

| | Backend (Python) | Portal administrativo (PHP) | Portal del cliente (JavaScript) |
| --- | --- | --- | --- |
| Clases y herencia | `Entidad` → `Cuenta` → `Usuario`, `Cliente`; `Repositorio` → `RepositorioVehiculos` | `ApiException` extiende `RuntimeException` | `Entidad` → `Vehiculo`, `Extra`, `Factura` |
| Encapsulamiento | Atributos privados en `Configuracion` (`__url`, `__clave`) | Propiedades `private` en `ApiClient`, `RecursoService`, `Entidad` | Campos privados `#` en `ApiCliente`, `Calculadora`, `Sesion` |
| Composición | `ServicioAlquileres` usa `ServicioCatalogo` y `ServicioFacturacion` | `RecursoService` y `AuthService` usan `ApiClient` | `App` usa `ApiCliente`, `Sesion` y `Calculadora` |
| Funciones puras y lambdas | `app/funcional.py`: `dias_entre`, `sumar`, `redondear` | `src/funciones.php`: `buscar`, `sumar`, `dinero` | `js/funcional.js`: `sumar`, `diasEntre`, `filtrarVehiculos` |
| Orden superior | `crear_crud` (fábrica de routers), `componer`, `cumple_todos` | Funciones flecha `fn` pasadas a `array_map` y `array_filter` | `porMarca`, `cumpleTodos`, `componer` |
| map / filter / reduce | `filtrar_vehiculos`, `Cotizacion.subtotal`, `indexar` | `array_map`, `array_filter`, `array_reduce` | `filter` en el catálogo, `reduce` en los totales |

## Integrantes

| Integrante | Módulo |
| --- | --- |
| Reinaldo Ernesto Rojas Castellanos | Backend REST (Python) |
| Joel fernando izaguirre | Portal administrativo (PHP) |
| Angel Leonardo Sanchez | Portal del cliente (JavaScript) |
