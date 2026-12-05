# Manual de usuario

El sistema RentaCar tiene dos portales que trabajan sobre la misma API:

| Portal | Para quién | Dirección local | Cuenta de prueba |
| --- | --- | --- | --- |
| Portal del cliente (JavaScript) | Personas que quieren rentar un vehículo | http://127.0.0.1:5500 | `cliente@demo.com` / `cliente123` |
| Portal administrativo (PHP) | Administradores y empleados de la empresa | http://127.0.0.1:8080 | `admin` / `admin123` o `empleado` / `empleado123` |

Antes de usar cualquiera de los dos, el backend debe estar encendido (ver [cómo ejecutar](../README.md#cómo-ejecutar)). Todos los pagos son simulados: no se cobra dinero real.

---

## 1. Portal del cliente

### 1.1 Ver los vehículos

1. Abra http://127.0.0.1:5500. La página inicial muestra los vehículos con su tipo, año, precio por día y unidades disponibles.
2. Use **Marca** y **Año** para filtrar el catálogo. El conteo de arriba se actualiza al instante.
3. Desmarque **Solo disponibles** para ver también los vehículos que no se pueden rentar. Aparecen en gris con el motivo: *Sin unidades por ahora* o *Fuera de servicio*.

### 1.2 Calcular el costo

1. Entre a **Calculadora** en el menú, o pulse **Calcular costo** en un vehículo.
2. Elija el vehículo, la cantidad de días y los extras (GPS, silla para niño, seguro total, conductor adicional).
3. El desglose muestra cada línea, el subtotal, el ISV del 15 % y el total, y se actualiza con cada cambio.
4. Pulse **Reservar este vehículo** para pasar a la reserva con esos datos.

### 1.3 Crear una cuenta o ingresar

- **Crear cuenta:** pulse **Crear cuenta**, complete nombre, identidad, teléfono, correo y clave, y pulse **Registrarme**. Quedará con la sesión iniciada.
- **Ingresar:** pulse **Ingresar** y escriba su correo y clave.
- Si intenta reservar sin haber ingresado, el portal le pide ingresar primero y luego abre la reserva que había elegido.
- **Salir** cierra la sesión.

### 1.4 Reservar y obtener la factura

1. Pulse **Reservar** en un vehículo disponible.
2. Elija la fecha de inicio (desde hoy) y la de devolución, los extras y el método de pago (tarjeta, efectivo o transferencia).
3. Revise el desglose y pulse **Confirmar reserva**.
4. Se muestra la factura con número, fecha, datos del cliente, detalle, subtotal, impuesto y total.
5. Pulse **Imprimir factura** para imprimirla o guardarla como PDF desde el navegador.

Al confirmar, el sistema descuenta una unidad del vehículo, crea el alquiler, la factura y el pago simulado.

### 1.5 Mis reservas

En **Mis reservas** aparece cada reserva con el vehículo, el período, los días, el estado y el total. El botón **Ver factura** abre la factura de esa reserva.

---

## 2. Portal administrativo

### 2.1 Ingresar

Abra http://127.0.0.1:8080 y escriba su usuario y contraseña. El rol **admin** ve todos los módulos; el rol **empleado** ve todos menos **Usuarios**. **Salir**, arriba a la derecha, cierra la sesión.

### 2.2 Inicio

Muestra el resumen del negocio: vehículos registrados, unidades disponibles, alquileres activos, clientes y monto de pagos aprobados, además de los alquileres más recientes. El botón **+ Nuevo alquiler** lleva directo a registrar uno.

### 2.3 Operaciones comunes

Todos los módulos del menú **Gestión** funcionan igual:

| Acción | Cómo |
| --- | --- |
| Buscar | Escriba en **Buscar** y pulse **Filtrar**; **Limpiar** quita el filtro |
| Crear | **+ Crear registro**, complete los campos con * y pulse **Guardar** |
| Ver | **Ver** en la fila del registro |
| Editar | **Editar**, cambie los datos y pulse **Guardar** |
| Eliminar | **Eliminar** y confirme el mensaje |

Si la API rechaza una operación (por ejemplo, un correo repetido o un vehículo sin unidades), el mensaje de error aparece arriba de la página.

### 2.4 Módulos

| Módulo | Qué permite |
| --- | --- |
| **Usuarios** (solo admin) | Crear y administrar las cuentas del personal, su rol y si están activas. Al editar, la contraseña se deja vacía para conservarla. |
| **Clientes** | Registrar clientes. **Ver** un cliente muestra también su historial de alquileres y facturas. |
| **Flota vehicular** | Administrar marca, modelo, año, tipo, precio por día, unidades y si el vehículo está activo. Filtros por marca, año y **Solo disponibles**. La columna *Disponible* indica si se puede alquilar. |
| **Alquileres** | Registrar un alquiler: cliente, vehículo disponible, fechas, extras y método de pago. **Consultar cotización** muestra el costo sin reservar; **Guardar** crea el alquiler, la factura y el pago, descuenta una unidad y abre la factura. Al editar solo se cambia el estado: **finalizado** o **cancelado** devuelven la unidad al inventario, y **cancelado** además anula sus pagos. Cuando pasa la fecha de devolución, el alquiler se finaliza solo. Un alquiler con factura o pagos no se puede eliminar: se cancela. Filtro por estado. |
| **Facturas** | Ver las facturas con su detalle y los datos del cliente, e **Imprimir factura**. Crear genera la factura de un alquiler que todavía no tiene. Al editar solo se cambia la fecha. |
| **Pagos** | Registrar pagos simulados ligados a un alquiler y, si se quiere, a una factura. Al editar se cambian monto, método y estado (aprobado, pendiente o anulado). La suma de pagos no puede superar el total del alquiler; los pagos de un alquiler cancelado quedan anulados. |
| **Compras e inventario** | Registrar compras de unidades. Al guardar, la cantidad comprada se **suma automáticamente** al inventario del vehículo; al eliminar una compra se resta. Al editar se cambian costo, proveedor y fecha. |
| **Servicios adicionales** | Administrar los extras y su precio por día. |

### 2.5 Prueba completa de la integración

1. En **Compras e inventario**, registre una compra y verifique en **Flota vehicular** que subieron las unidades.
2. En **Alquileres**, cree un alquiler: se genera la factura y el pago, y baja una unidad.
3. Edite ese alquiler y cámbielo a **finalizado**: la unidad vuelve al inventario.
4. En el portal del cliente, haga una reserva y verifique que aparece en **Alquileres**, **Facturas** y **Pagos** del portal administrativo.
