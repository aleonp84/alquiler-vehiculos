# Nombre: Reinaldo Ernesto Rojas Castellanos
# No. de cuenta: 20241001110

from datetime import date
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, model_validator

MetodoPago = Literal["tarjeta", "efectivo", "transferencia"]


class Esquema(BaseModel):
    def datos(self) -> dict:
        return self.model_dump(exclude_unset=True)


class Login(Esquema):
    usuario: str = Field(min_length=1)
    clave: str = Field(min_length=1)
    tipo: Literal["admin", "cliente"] = "cliente"


class UsuarioNuevo(Esquema):
    nombre: str = Field(min_length=2)
    usuario: str = Field(min_length=3)
    clave: str = Field(min_length=4)
    rol: Literal["admin", "empleado"] = "empleado"
    activo: bool = True


class UsuarioCambios(Esquema):
    nombre: str | None = Field(default=None, min_length=2)
    usuario: str | None = Field(default=None, min_length=3)
    clave: str | None = Field(default=None, min_length=4)
    rol: Literal["admin", "empleado"] | None = None
    activo: bool | None = None


class ClienteNuevo(Esquema):
    nombre: str = Field(min_length=2)
    identidad: str = Field(min_length=5)
    telefono: str = Field(min_length=4)
    correo: EmailStr
    clave: str = Field(min_length=4)


class ClienteCambios(Esquema):
    nombre: str | None = Field(default=None, min_length=2)
    identidad: str | None = Field(default=None, min_length=5)
    telefono: str | None = Field(default=None, min_length=4)
    correo: EmailStr | None = None
    clave: str | None = Field(default=None, min_length=4)
    activo: bool | None = None


class VehiculoNuevo(Esquema):
    marca: str = Field(min_length=1)
    modelo: str = Field(min_length=1)
    anio: int = Field(ge=1990, le=2100)
    tipo: str = Field(min_length=1)
    precio_dia: float = Field(gt=0)
    cantidad: int = Field(default=0, ge=0)
    activo: bool = True


class VehiculoCambios(Esquema):
    marca: str | None = Field(default=None, min_length=1)
    modelo: str | None = Field(default=None, min_length=1)
    anio: int | None = Field(default=None, ge=1990, le=2100)
    tipo: str | None = Field(default=None, min_length=1)
    precio_dia: float | None = Field(default=None, gt=0)
    cantidad: int | None = Field(default=None, ge=0)
    activo: bool | None = None


class ExtraNuevo(Esquema):
    clave: str = Field(min_length=1)
    nombre: str = Field(min_length=1)
    precio_dia: float = Field(ge=0)


class ExtraCambios(Esquema):
    clave: str | None = Field(default=None, min_length=1)
    nombre: str | None = Field(default=None, min_length=1)
    precio_dia: float | None = Field(default=None, ge=0)


class Periodo(Esquema):
    fecha_inicio: date
    fecha_fin: date

    @model_validator(mode="after")
    def validar_fechas(self):
        if self.fecha_fin < self.fecha_inicio:
            raise ValueError("La fecha de devolución no puede ser anterior a la de retiro")
        return self


class Cotizar(Periodo):
    vehiculo_id: int
    extras: list[str] = []


class Reserva(Cotizar):
    cliente_id: int
    metodo_pago: MetodoPago = "efectivo"

    @model_validator(mode="after")
    def validar_inicio(self):
        if self.fecha_inicio < date.today():
            raise ValueError("La fecha de retiro no puede ser anterior a hoy")
        return self


class AlquilerCambios(Esquema):
    estado: Literal["activo", "finalizado", "cancelado"] | None = None


class FacturaNueva(Esquema):
    alquiler_id: int


class FacturaCambios(Esquema):
    fecha: date | None = None


class PagoNuevo(Esquema):
    alquiler_id: int
    factura_id: int | None = None
    monto: float = Field(gt=0)
    metodo: MetodoPago
    estado: Literal["aprobado", "pendiente", "anulado"] = "aprobado"


class PagoCambios(Esquema):
    monto: float | None = Field(default=None, gt=0)
    metodo: MetodoPago | None = None
    estado: Literal["aprobado", "pendiente", "anulado"] | None = None


class CompraNueva(Esquema):
    vehiculo_id: int
    cantidad: int = Field(gt=0)
    costo_unitario: float = Field(ge=0)
    proveedor: str = Field(min_length=1)
    fecha: date | None = None


class CompraCambios(Esquema):
    costo_unitario: float | None = Field(default=None, ge=0)
    proveedor: str | None = Field(default=None, min_length=1)
    fecha: date | None = None
