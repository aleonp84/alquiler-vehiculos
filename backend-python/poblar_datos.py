import json
import sys
import urllib.error
import urllib.request
from datetime import date, timedelta

sys.stdout.reconfigure(encoding="utf-8")
API = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000").rstrip("/")

USUARIOS = [
    {"nombre": "Mariela Castillo", "usuario": "mcastillo", "clave": "admin2026", "rol": "admin"},
    {"nombre": "Carlos Mejía", "usuario": "cmejia", "clave": "admin2026", "rol": "admin"},
    {"nombre": "Daniela Flores", "usuario": "dflores", "clave": "empleado2026", "rol": "empleado"},
    {"nombre": "Luis Ramírez", "usuario": "lramirez", "clave": "empleado2026", "rol": "empleado"},
]

CLIENTES = [
    {"nombre": "Ana Lucía Martínez", "identidad": "0801-1995-10231", "telefono": "9876-1020", "correo": "ana.martinez@demo.hn"},
    {"nombre": "José Antonio Reyes", "identidad": "0801-1988-04512", "telefono": "3345-8812", "correo": "jose.reyes@demo.hn"},
    {"nombre": "María Fernanda López", "identidad": "0501-2000-07788", "telefono": "9654-2231", "correo": "maria.lopez@demo.hn"},
    {"nombre": "Kevin Alexander Cruz", "identidad": "0801-1999-12345", "telefono": "8890-4410", "correo": "kevin.cruz@demo.hn"},
    {"nombre": "Gabriela Sofía Pineda", "identidad": "1804-1993-00871", "telefono": "9512-7766", "correo": "gabriela.pineda@demo.hn"},
    {"nombre": "Roberto Carlos Zelaya", "identidad": "0801-1985-09934", "telefono": "3221-0098", "correo": "roberto.zelaya@demo.hn"},
    {"nombre": "Daniela Michelle Aguilar", "identidad": "0601-2001-03356", "telefono": "9788-5543", "correo": "daniela.aguilar@demo.hn"},
    {"nombre": "Fernando José Hernández", "identidad": "0801-1990-06620", "telefono": "8765-3321", "correo": "fernando.hernandez@demo.hn"},
]
CLAVE_CLIENTES = "cliente123"

COMPRAS = [
    ("Kia", "Sportage", 2, 620000, "Autos del Norte S.A."),
    ("Toyota", "Corolla", 2, 540000, "Toyota Honduras"),
    ("Honda", "CR-V", 1, 710000, "Honda Motors Tegucigalpa"),
    ("Suzuki", "Swift", 1, 380000, "Autos del Norte S.A."),
]

RESERVAS = [
    ("ana.martinez@demo.hn", "Toyota", "Corolla", 0, 3, ["seguro"], "tarjeta", "finalizado"),
    ("jose.reyes@demo.hn", "Toyota", "Hilux", 0, 5, ["gps", "seguro"], "transferencia", "finalizado"),
    ("maria.lopez@demo.hn", "Suzuki", "Swift", 0, 2, [], "efectivo", "finalizado"),
    ("kevin.cruz@demo.hn", "Hyundai", "Accent", 2, 4, ["conductor"], "tarjeta", "cancelado"),
    ("gabriela.pineda@demo.hn", "Honda", "CR-V", 0, 7, ["gps", "silla", "seguro"], "transferencia", "finalizado"),
    ("roberto.zelaya@demo.hn", "Kia", "Sportage", 3, 6, ["seguro"], "efectivo", "activo"),
    ("ana.martinez@demo.hn", "Hyundai", "Accent", 5, 3, ["gps"], "efectivo", "activo"),
    ("daniela.aguilar@demo.hn", "Toyota", "Corolla", 2, 2, ["silla"], "tarjeta", "cancelado"),
    ("fernando.hernandez@demo.hn", "Mitsubishi", "L200", 4, 4, ["gps", "conductor"], "transferencia", "activo"),
    ("jose.reyes@demo.hn", "Suzuki", "Swift", 6, 1, [], "tarjeta", "activo"),
    ("maria.lopez@demo.hn", "Toyota", "Hilux", 0, 3, ["seguro", "conductor"], "efectivo", "finalizado"),
    ("kevin.cruz@demo.hn", "Toyota", "Corolla", 3, 5, ["gps"], "transferencia", "activo"),
    ("gabriela.pineda@demo.hn", "Suzuki", "Swift", 8, 2, ["silla"], "tarjeta", "activo"),
]


class ErrorApi(Exception):
    def __init__(self, codigo, mensaje):
        super().__init__(mensaje)
        self.codigo = codigo


def pedir(metodo, ruta, datos=None):
    cuerpo = json.dumps(datos).encode() if datos is not None else None
    solicitud = urllib.request.Request(API + ruta, data=cuerpo, method=metodo, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(solicitud, timeout=30) as respuesta:
            texto = respuesta.read().decode()
            return json.loads(texto) if texto else None
    except urllib.error.HTTPError as error:
        texto = error.read().decode()
        try:
            detalle = json.loads(texto).get("detail", texto)
        except ValueError:
            detalle = texto
        raise ErrorApi(error.code, str(detalle)) from None
    except urllib.error.URLError:
        sys.exit("No se pudo conectar con " + API + ". Encienda el backend con uvicorn y vuelva a intentar.")


def crear_o_buscar(ruta, datos, campo):
    try:
        pedir("POST", ruta, datos)
        print("  creado:   " + datos[campo])
        return True
    except ErrorApi as error:
        if error.codigo == 409:
            print("  ya existía: " + datos[campo])
            return False
        raise


def buscar_vehiculo(vehiculos, marca, modelo):
    return next((v for v in vehiculos if v["marca"] == marca and v["modelo"] == modelo), None)


def main():
    pedir("GET", "/")

    print("\n1. Usuarios del portal administrativo")
    for usuario in USUARIOS:
        crear_o_buscar("/usuarios", {**usuario, "activo": True}, "usuario")

    print("\n2. Clientes")
    for cliente in CLIENTES:
        crear_o_buscar("/clientes", {**cliente, "clave": CLAVE_CLIENTES}, "correo")
    clientes = {c["correo"]: c for c in pedir("GET", "/clientes")}

    vehiculos = pedir("GET", "/vehiculos")
    proveedores = {c["proveedor"] for c in pedir("GET", "/compras")}

    print("\n3. Compras de inventario")
    if proveedores & {c[4] for c in COMPRAS}:
        print("  ya se habían registrado; se omiten")
    else:
        for marca, modelo, cantidad, costo, proveedor in COMPRAS:
            vehiculo = buscar_vehiculo(vehiculos, marca, modelo)
            if not vehiculo:
                print("  no existe el vehículo " + marca + " " + modelo)
                continue
            pedir("POST", "/compras", {"vehiculo_id": vehiculo["id"], "cantidad": cantidad, "costo_unitario": costo, "proveedor": proveedor})
            print("  +" + str(cantidad) + " " + marca + " " + modelo + " (" + proveedor + ")")

    print("\n4. Reservas con distintos métodos de pago")
    con_historial = [c for c in CLIENTES if pedir("GET", "/clientes/" + str(clientes[c["correo"]]["id"]) + "/alquileres")]
    if con_historial:
        print("  los clientes ya tienen reservas; se omiten para no duplicar")
    else:
        hoy = date.today()
        for correo, marca, modelo, desde, dias, extras, metodo, estado in RESERVAS:
            vehiculo = buscar_vehiculo(pedir("GET", "/vehiculos"), marca, modelo)
            if not vehiculo or not vehiculo["disponible"]:
                print("  sin unidades de " + marca + " " + modelo + "; se omite")
                continue
            inicio = hoy + timedelta(days=desde)
            try:
                factura = pedir("POST", "/reservas", {
                    "cliente_id": clientes[correo]["id"],
                    "vehiculo_id": vehiculo["id"],
                    "fecha_inicio": inicio.isoformat(),
                    "fecha_fin": (inicio + timedelta(days=dias)).isoformat(),
                    "extras": extras,
                    "metodo_pago": metodo,
                })
            except ErrorApi as error:
                print("  no se pudo reservar " + marca + " " + modelo + ": " + str(error))
                continue
            if estado != "activo":
                pedir("PUT", "/alquileres/" + str(factura["alquiler_id"]), {"estado": estado})
            print("  " + factura["numero"] + " " + clientes[correo]["nombre"] + " - " + marca + " " + modelo
                  + " - " + metodo + " - L " + format(factura["total"], ",.2f") + " - " + estado)

    pagos = pedir("GET", "/pagos")
    alquileres = pedir("GET", "/alquileres")
    print("\nResumen")
    print("  clientes: " + str(len(pedir("GET", "/clientes"))))
    print("  usuarios: " + str(len(pedir("GET", "/usuarios"))))
    print("  alquileres: " + str(len(alquileres)) + " (" + ", ".join(
        e + " " + str(sum(1 for a in alquileres if a["estado"] == e)) for e in ["activo", "finalizado", "cancelado"]) + ")")
    for metodo in ["tarjeta", "efectivo", "transferencia"]:
        del_metodo = [p for p in pagos if p["metodo"] == metodo and p["estado"] == "aprobado"]
        print("  pagos aprobados con " + metodo + ": " + str(len(del_metodo)) + " (L " + format(sum(float(p["monto"]) for p in del_metodo), ",.2f") + ")")
    print("\nListo. Clave de los clientes nuevos: " + CLAVE_CLIENTES)


if __name__ == "__main__":
    main()
