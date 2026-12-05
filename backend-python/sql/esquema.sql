-- Nombre: Reinaldo Ernesto Rojas Castellanos
-- No. de cuenta: 20241001110
-- Esquema PostgreSQL (Supabase) del sistema de alquiler de vehículos

create table usuarios (
  id bigint generated always as identity primary key,
  nombre text not null,
  usuario text not null unique,
  clave text not null,
  rol text not null default 'empleado' check (rol in ('admin','empleado')),
  activo boolean not null default true,
  creado_en timestamptz not null default now()
);

create table clientes (
  id bigint generated always as identity primary key,
  nombre text not null,
  identidad text not null unique,
  telefono text not null,
  correo text not null unique,
  clave text not null,
  activo boolean not null default true,
  creado_en timestamptz not null default now()
);

create table vehiculos (
  id bigint generated always as identity primary key,
  marca text not null,
  modelo text not null,
  anio int not null check (anio between 1990 and 2100),
  tipo text not null,
  precio_dia numeric(10,2) not null check (precio_dia > 0),
  cantidad int not null default 0 check (cantidad >= 0),
  activo boolean not null default true,
  creado_en timestamptz not null default now()
);

create table extras (
  id bigint generated always as identity primary key,
  clave text not null unique,
  nombre text not null,
  precio_dia numeric(10,2) not null check (precio_dia >= 0)
);

create table configuracion (
  clave text primary key,
  valor text not null
);

create table alquileres (
  id bigint generated always as identity primary key,
  cliente_id bigint not null references clientes(id),
  vehiculo_id bigint not null references vehiculos(id),
  fecha_inicio date not null,
  fecha_fin date not null,
  dias int not null check (dias > 0),
  precio_dia numeric(10,2) not null,
  total numeric(12,2) not null default 0,
  estado text not null default 'activo' check (estado in ('activo','finalizado','cancelado')),
  creado_en timestamptz not null default now(),
  check (fecha_fin >= fecha_inicio)
);
create index on alquileres (cliente_id);
create index on alquileres (vehiculo_id);

create table alquiler_extras (
  alquiler_id bigint not null references alquileres(id) on delete cascade,
  extra_id bigint not null references extras(id),
  precio_dia numeric(10,2) not null,
  primary key (alquiler_id, extra_id)
);
create index on alquiler_extras (extra_id);

create sequence factura_numero_seq;

create table facturas (
  id bigint generated always as identity primary key,
  numero text not null unique default ('F-' || lpad(nextval('factura_numero_seq')::text, 6, '0')),
  fecha date not null default current_date,
  cliente_id bigint not null references clientes(id),
  alquiler_id bigint not null references alquileres(id) on delete cascade,
  subtotal numeric(12,2) not null,
  impuesto numeric(12,2) not null,
  total numeric(12,2) not null,
  creado_en timestamptz not null default now()
);
create index on facturas (cliente_id);
create index on facturas (alquiler_id);

create table factura_detalle (
  id bigint generated always as identity primary key,
  factura_id bigint not null references facturas(id) on delete cascade,
  descripcion text not null,
  cantidad int not null,
  precio numeric(10,2) not null,
  importe numeric(12,2) not null
);
create index on factura_detalle (factura_id);

create table pagos (
  id bigint generated always as identity primary key,
  alquiler_id bigint not null references alquileres(id) on delete cascade,
  factura_id bigint references facturas(id) on delete set null,
  monto numeric(12,2) not null check (monto > 0),
  metodo text not null check (metodo in ('tarjeta','efectivo','transferencia')),
  estado text not null default 'aprobado' check (estado in ('aprobado','pendiente','anulado')),
  fecha timestamptz not null default now()
);
create index on pagos (alquiler_id);
create index on pagos (factura_id);

create table compras (
  id bigint generated always as identity primary key,
  vehiculo_id bigint not null references vehiculos(id),
  cantidad int not null check (cantidad > 0),
  costo_unitario numeric(12,2) not null check (costo_unitario >= 0),
  proveedor text not null,
  fecha date not null default current_date,
  creado_en timestamptz not null default now()
);
create index on compras (vehiculo_id);

create or replace function public.ajustar_inventario(p_vehiculo bigint, p_delta int)
returns int
language sql
set search_path = ''
as $$
  update public.vehiculos set cantidad = cantidad + p_delta where id = p_vehiculo returning cantidad;
$$;
revoke execute on function public.ajustar_inventario(bigint, int) from public, anon, authenticated;

alter table usuarios enable row level security;
alter table clientes enable row level security;
alter table vehiculos enable row level security;
alter table extras enable row level security;
alter table configuracion enable row level security;
alter table alquileres enable row level security;
alter table alquiler_extras enable row level security;
alter table facturas enable row level security;
alter table factura_detalle enable row level security;
alter table pagos enable row level security;
alter table compras enable row level security;

-- Datos iniciales (las claves demo se cifran con PBKDF2 en el primer inicio de sesión)
insert into configuracion (clave, valor) values ('impuesto', '0.15');

insert into usuarios (nombre, usuario, clave, rol) values
  ('Administrador', 'admin', 'admin123', 'admin'),
  ('Empleado Demo', 'empleado', 'empleado123', 'empleado');

insert into clientes (nombre, identidad, telefono, correo, clave) values
  ('Cliente Demo', '0801-1999-00001', '9999-0000', 'cliente@demo.com', 'cliente123');

insert into extras (clave, nombre, precio_dia) values
  ('gps', 'GPS', 150),
  ('silla', 'Silla para niño', 120),
  ('seguro', 'Seguro total', 350),
  ('conductor', 'Conductor adicional', 200);

insert into vehiculos (marca, modelo, anio, tipo, precio_dia, cantidad, activo) values
  ('Toyota', 'Corolla', 2022, 'Sedán', 1200, 4, true),
  ('Toyota', 'Hilux', 2023, 'Pickup', 2100, 3, true),
  ('Honda', 'CR-V', 2021, 'SUV', 1800, 2, true),
  ('Hyundai', 'Accent', 2020, 'Sedán', 950, 5, true),
  ('Kia', 'Sportage', 2024, 'SUV', 1900, 0, true),
  ('Nissan', 'Frontier', 2019, 'Pickup', 1700, 2, false),
  ('Mitsubishi', 'L200', 2022, 'Pickup', 1950, 1, true),
  ('Suzuki', 'Swift', 2023, 'Hatchback', 850, 3, true);
