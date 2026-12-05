# Nombre: Reinaldo Ernesto Rojas Castellanos
# No. de cuenta: 20241001110

from dataclasses import asdict, dataclass, field, fields
from functools import reduce

from app.funcional import redondear
from app.seguridad import verificar


@dataclass
class Entidad:
    id: int | None = None

    @classmethod
    def desde_dict(cls, datos: dict):
        nombres = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in datos.items() if k in nombres})

    def a_dict(self) -> dict:
        return asdict(self)


@dataclass
class Cuenta(Entidad):
    nombre: str = ""
    clave: str = field(default="", repr=False)
    activo: bool = True

    def verificar_clave(self, clave: str) -> bool:
        return self.activo and verificar(clave, self.clave)

    def publico(self) -> dict:
        return {k: v for k, v in self.a_dict().items() if k != "clave"}


@dataclass
class Usuario(Cuenta):
    usuario: str = ""
    rol: str = "empleado"

    def publico(self) -> dict:
        return {**super().publico(), "tipo": "admin"}


@dataclass
class Cliente(Cuenta):
    identidad: str = ""
    telefono: str = ""
    correo: str = ""

    def publico(self) -> dict:
        return {**super().publico(), "tipo": "cliente"}

    def datos_factura(self) -> dict:
        return {"nombre": self.nombre, "identidad": self.identidad, "telefono": self.telefono, "correo": self.correo}


@dataclass
class Vehiculo(Entidad):
    marca: str = ""
    modelo: str = ""
    anio: int = 0
    tipo: str = ""
    precio_dia: float = 0
    cantidad: int = 0
    activo: bool = True

    @property
    def disponible(self) -> bool:
        return self.activo and self.cantidad > 0

    @property
    def nombre(self) -> str:
        return f"{self.marca} {self.modelo} {self.anio}"

    def a_dict(self) -> dict:
        return {**super().a_dict(), "disponible": self.disponible}


@dataclass
class Extra(Entidad):
    clave: str = ""
    nombre: str = ""
    precio_dia: float = 0


@dataclass
class LineaFactura:
    descripcion: str
    cantidad: int
    precio: float

    @property
    def importe(self) -> float:
        return redondear(self.cantidad * self.precio)

    def a_dict(self) -> dict:
        return {**asdict(self), "importe": self.importe}


@dataclass
class Cotizacion:
    dias: int
    tasa: float
    lineas: list[LineaFactura] = field(default_factory=list)

    @property
    def subtotal(self) -> float:
        return redondear(reduce(lambda total, linea: total + linea.importe, self.lineas, 0))

    @property
    def impuesto(self) -> float:
        return redondear(self.subtotal * self.tasa)

    @property
    def total(self) -> float:
        return redondear(self.subtotal + self.impuesto)

    def a_dict(self) -> dict:
        return {
            "dias": self.dias,
            "detalle": list(map(lambda linea: linea.a_dict(), self.lineas)),
            "subtotal": self.subtotal,
            "impuesto": self.impuesto,
            "total": self.total,
        }
