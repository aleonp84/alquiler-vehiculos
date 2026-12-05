# Diagrama de base de datos

Base de datos PostgreSQL en Supabase, definida en [`backend-python/sql/esquema.sql`](../backend-python/sql/esquema.sql). Tiene 11 tablas.

```mermaid
erDiagram
    USUARIOS {
        bigint id PK
        text nombre
        text usuario UK
        text clave
        text rol "admin o empleado"
        boolean activo
        timestamptz creado_en
    }
    CLIENTES {
        bigint id PK
        text nombre
        text identidad UK
        text telefono
        text correo UK
        text clave
        boolean activo
        timestamptz creado_en
    }
    VEHICULOS {
        bigint id PK
        text marca
        text modelo
        int anio "1990 a 2100"
        text tipo
        numeric precio_dia "mayor que 0"
        int cantidad "0 o más"
        boolean activo
        timestamptz creado_en
    }
    EXTRAS {
        bigint id PK
        text clave UK
        text nombre
        numeric precio_dia
    }
    CONFIGURACION {
        text clave PK
        text valor
    }
    ALQUILERES {
        bigint id PK
        bigint cliente_id FK
        bigint vehiculo_id FK
        date fecha_inicio
        date fecha_fin
        int dias
        numeric precio_dia
        numeric total
        text estado "activo, finalizado o cancelado"
        timestamptz creado_en
    }
    ALQUILER_EXTRAS {
        bigint alquiler_id PK, FK
        bigint extra_id PK, FK
        numeric precio_dia
    }
    FACTURAS {
        bigint id PK
        text numero UK "F-000001"
        date fecha
        bigint cliente_id FK
        bigint alquiler_id FK
        numeric subtotal
        numeric impuesto
        numeric total
        timestamptz creado_en
    }
    FACTURA_DETALLE {
        bigint id PK
        bigint factura_id FK
        text descripcion
        int cantidad
        numeric precio
        numeric importe
    }
    PAGOS {
        bigint id PK
        bigint alquiler_id FK
        bigint factura_id FK "opcional"
        numeric monto
        text metodo "tarjeta, efectivo o transferencia"
        text estado "aprobado, pendiente o anulado"
        timestamptz fecha
    }
    COMPRAS {
        bigint id PK
        bigint vehiculo_id FK
        int cantidad
        numeric costo_unitario
        text proveedor
        date fecha
        timestamptz creado_en
    }
    CLIENTES ||--o{ ALQUILERES : "realiza"
    VEHICULOS ||--o{ ALQUILERES : "se alquila en"
    ALQUILERES ||--o{ ALQUILER_EXTRAS : "incluye"
    EXTRAS ||--o{ ALQUILER_EXTRAS : "se agrega a"
    CLIENTES ||--o{ FACTURAS : "recibe"
    ALQUILERES ||--o| FACTURAS : "se factura en"
    FACTURAS ||--|{ FACTURA_DETALLE : "contiene"
    ALQUILERES ||--o{ PAGOS : "se paga con"
    FACTURAS |o--o{ PAGOS : "respalda"
    VEHICULOS ||--o{ COMPRAS : "aumenta inventario"
```

![Diagrama entidad-relación](img/bd.png)

## Relaciones

| Relación | Tipo | Llave foránea |
| --- | --- | --- |
| Un cliente realiza muchos alquileres | 1 a N | `alquileres.cliente_id` |
| Un vehículo se alquila muchas veces | 1 a N | `alquileres.vehiculo_id` |
| Un alquiler incluye varios extras y un extra está en varios alquileres | N a N, mediante `alquiler_extras` | `alquiler_id`, `extra_id` |
| Un alquiler tiene a lo sumo una factura | 1 a 0..1 | `facturas.alquiler_id` |
| Un cliente recibe muchas facturas | 1 a N | `facturas.cliente_id` |
| Una factura contiene una o más líneas de detalle | 1 a N | `factura_detalle.factura_id` |
| Un alquiler se paga con uno o más pagos | 1 a N | `pagos.alquiler_id` |
| Un pago puede estar ligado a una factura | 0..1 a N | `pagos.factura_id` (opcional) |
| Un vehículo recibe muchas compras de inventario | 1 a N | `compras.vehiculo_id` |

`usuarios` (personal del portal administrativo) y `configuracion` (valores como el impuesto, `0.15`) no se relacionan con otras tablas.

## Reglas en la base de datos

- **Inventario:** la función `ajustar_inventario(vehiculo, delta)` suma o resta unidades en `vehiculos.cantidad`; la restricción `cantidad >= 0` impide quedar en negativo.
- **Número de factura:** se genera solo con la secuencia `factura_numero_seq` en el formato `F-000001`.
- **Borrado en cascada:** al eliminar un alquiler se eliminan sus extras, facturas y pagos; al eliminar una factura se elimina su detalle.
- **Valores permitidos:** `rol` (admin, empleado), `estado` del alquiler (activo, finalizado, cancelado), `metodo` de pago (tarjeta, efectivo, transferencia) y `estado` del pago (aprobado, pendiente, anulado).
- **Seguridad:** todas las tablas tienen Row Level Security activado; solo el backend, con la clave secreta, puede leer y escribir.
- **Contraseñas:** la columna `clave` de `usuarios` y `clientes` guarda un hash PBKDF2-SHA256 con sal (`pbkdf2_sha256$iteraciones$sal$hash`), nunca la contraseña en texto plano.
