# RentaCar — Portal administrativo PHP

## 1. Ejecutar en Windows (PowerShell)

El backend y el portal deben estar ejecutándose a la vez, en terminales distintas. Si ya tienes FastAPI funcionando en el puerto 8000, omite el primer bloque.

### Terminal 1 — backend del compañero

Desde una carpeta de trabajo (fuera del repositorio PHP):

```powershell
git clone --branch backend-python https://github.com/aleonp84/alquiler-vehiculos.git alquiler-backend
cd alquiler-backend/backend-python
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Abre `backend-python/.env` y completa la clave `SUPABASE_KEY` que facilita el compañero. No la compartas ni la subas a GitHub. Luego:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Verifica `http://127.0.0.1:8000/docs`.

### Terminal 2 — portal PHP

En la carpeta que contiene `portal-php/`:

```powershell
php -v
php -S 127.0.0.1:8080 -t portal-php
```

Si ya estás dentro de `portal-php`, usa `php -S 127.0.0.1:8080`. Si PHP no está en el PATH pero instalaste XAMPP, usa `C:\xampp\php\php.exe` en lugar de `php` (en PowerShell: `& 'C:\xampp\php\php.exe' -S 127.0.0.1:8080 -t portal-php`).

En el navegador abre `http://127.0.0.1:8080`. Usa las cuentas de prueba de la guía del equipo (si están creadas en Supabase): administrador `admin` / `admin123`; empleado `empleado` / `empleado123`. No son credenciales de producción ni existe un usuario fijo dentro del código del portal. La autenticación se valida exclusivamente en `/login`.

Para usar otra URL del backend, antes de arrancar PHP configura:

```powershell
$env:API_BASE_URL = 'http://127.0.0.1:8000'
```

No pongas `/docs` ni una URL de Supabase. PHP usa `config.php` como punto único de configuración.

## 2. Manual de usuario

| Pantalla | Operaciones |
|---|---|
| Inicio | Métricas consultadas a la API, últimos alquileres. |
| Usuarios | Crear, consultar, editar y eliminar cuentas; cambiar roles y estado. Solo administrador (decisión del portal). |
| Clientes | CRUD, historial de alquileres y facturas; contraseña nueva opcional al editar. |
| Flota vehicular | CRUD, búsqueda, marca, año y disponibilidad. Cantidad disponible proporcionada por API. |
| Alquileres | CRUD, filtro de estado, selección de cliente, vehículo disponible y extras; cotización y creación de reserva. La edición solo cambia el estado. |
| Facturas | CRUD; creación para alquiler sin factura; editar únicamente fecha, ver datos y detalle, imprimir o guardar como PDF desde el navegador. |
| Pagos | CRUD de pagos simulados; selección de alquiler y factura opcional; edición de monto, método y estado. |
| Compras e inventario | CRUD; registro de adquisiciones. La edición solo modifica proveedor, fecha y costo. |
| Servicios adicionales | CRUD de extras. |

Para demostrar la integración: crea un cliente y un vehículo (o usa registros de prueba); registra una compra; revisa la cantidad; cotiza un alquiler y guarda; revisa la factura automática y el pago; finaliza el alquiler y verifica que la unidad vuelve. Usa datos de prueba autorizados por el grupo. No crees otro pago si ya existe el pago automático, salvo que se trate de un pago adicional intencional. El backend calcula los montos, aplica el impuesto y controla el inventario; no se replican estas reglas en PHP.

## 3. Arquitectura y paradigmas

```mermaid
classDiagram
    class ApiClient {
        -string baseUrl
        +request(method, path, body)
    }
    class RecursoService {
        -ApiClient api
        -string recurso
        +listar(filtros)
        +obtener(id)
        +crear(datos)
        +actualizar(id, datos)
        +eliminar(id)
    }
    class AuthService {
        -ApiClient api
        +ingresar(usuario, clave)
    }
    class Entidad {
        -array datos
        +id()
        +get(campo, default)
        +toArray()
    }
    RecursoService --> ApiClient : composición
    AuthService --> ApiClient : composición
    RecursoService ..> Entidad : construye
```

- POO: `Entidad` encapsula los datos; `ApiClient` concentra transporte HTTP y errores; `RecursoService` y `AuthService` componen el cliente HTTP y separan responsabilidades.
- Funcional: en `src/funciones.php`, `buscar`, `sumar`, `contar` y `fechaValida` son funciones sin efectos externos. Se emplean `array_map`, `array_filter`, `array_reduce`, lambdas `fn` y un predicado `callable` de orden superior. `RecursoService::listar` transforma JSON en objetos usando `array_map`.
- `includes/modulos.php` define los campos y restricciones de cada recurso, basados en `app/esquemas.py` de FastAPI. `includes/formularios.php` valida y convierte los valores HTML a tipos JSON. `index.php` dirige las acciones y renderiza el panel. Se usa sesión PHP y token CSRF para formularios POST, escape HTML y confirmaciones de eliminación.
- Arquitectura: navegador → PHP → API FastAPI → Supabase. El portal JS utiliza la misma API por separado. El diagrama de base de datos pertenece al backend (`backend-python/sql/esquema.sql`).

## 4. Subir al repositorio del equipo

En una carpeta de trabajo, clona el repositorio y crea tu rama desde `main` (si ya existe `portal-php`, cambia a esa rama en vez de crearla):

```powershell
git clone https://github.com/aleonp84/alquiler-vehiculos.git
cd alquiler-vehiculos
git switch main
git pull --ff-only origin main
git branch -a
git switch -c portal-php
```

Si `origin/portal-php` ya aparece, sustituye el último comando por `git switch --track origin/portal-php` (o `git switch portal-php` si existe localmente). Copia aquí la carpeta `portal-php` completa del ZIP, de forma que quede al lado de `cliente-js` y no dentro de ella. No copies el ZIP entero al repositorio ni alteres la rama del compañero.

```powershell
git add portal-php/
git status
git commit -m "Implementar portal administrativo PHP de RentaCar"
git push -u origin portal-php
```

Debes tener permisos de colaborador. Abre https://github.com/aleonp84/alquiler-vehiculos y verifica la rama `portal-php`. Crea un Pull Request hacia `main` cuando el equipo esté listo para integrar. No fusiones cambios ajenos sin coordinar.

## 5. Pruebas y límites

- Validación de sintaxis: `php -l` aplicado a todos los archivos PHP.
- Prueba automatizada local: desde `portal-php`, ejecuta `python tests/smoke.py` (PHP y Python en PATH). Arranca un servidor HTTP simulado y PHP en puertos locales libres, realiza peticiones y cierra ambos. La prueba no utiliza Supabase ni modifica registros reales. No reemplaza las pruebas contra FastAPI real ni verifica sus transacciones.
- Se consultó el código público de la rama `backend-python`: `app/esquemas.py`, `app/rutas/operaciones.py`, `app/rutas/catalogo.py`, `app/rutas/clientes.py`, `app/servicios.py` y `app/rutas/__init__.py`. La integración real sigue pendiente de ejecutar el backend con su configuración privada.
- El proyecto académico usa login simple. Los endpoints consultados no muestran autenticación/autorización global de la API; el control de sesión y roles aquí protege el portal, no la API por sí sola. No se debe publicar con datos reales ni claves de demostración sin agregar autenticación y autorización al backend, contraseñas con hash, HTTPS, etc. GitHub almacena código; GitHub Pages no ejecuta PHP. La ejecución local es suficiente según el enunciado.

Referencia didáctica: https://frontend-php-pi.vercel.app/ (ejemplo original de CRUD de usuarios, adaptado a RentaCar).
