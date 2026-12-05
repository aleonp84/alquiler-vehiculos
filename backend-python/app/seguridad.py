# Nombre: Reinaldo Ernesto Rojas Castellanos
# No. de cuenta: 20241001110

import hashlib
import hmac
import secrets

PREFIJO = "pbkdf2_sha256"
ITERACIONES = 120_000


def _derivar(clave: str, sal: str, iteraciones: int) -> str:
    return hashlib.pbkdf2_hmac("sha256", clave.encode(), bytes.fromhex(sal), iteraciones).hex()


def esta_cifrada(guardada: str) -> bool:
    return guardada.startswith(PREFIJO + "$")


def cifrar(clave: str) -> str:
    sal = secrets.token_hex(16)
    return f"{PREFIJO}${ITERACIONES}${sal}${_derivar(clave, sal, ITERACIONES)}"


def verificar(clave: str, guardada: str) -> bool:
    if not esta_cifrada(guardada):
        return hmac.compare_digest(clave.encode(), guardada.encode())
    _, iteraciones, sal, resumen = guardada.split("$")
    return hmac.compare_digest(_derivar(clave, sal, int(iteraciones)), resumen)


def cifrar_clave(datos: dict) -> dict:
    return {**datos, "clave": cifrar(datos["clave"])} if datos.get("clave") else datos
