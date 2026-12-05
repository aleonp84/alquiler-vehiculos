# Nombre: Reinaldo Ernesto Rojas Castellanos
# No. de cuenta: 20241001110

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import configuracion
from app.errores import ErrorNegocio
from app.rutas import routers

app = FastAPI(title="RentaCar API", version="1.0.0", description="Backend REST del sistema de alquiler de vehículos")

app.add_middleware(
    CORSMiddleware,
    allow_origins=configuracion().origenes,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(ErrorNegocio)
def manejar_error_negocio(_: Request, error: ErrorNegocio) -> JSONResponse:
    return JSONResponse(status_code=error.codigo, content={"detail": error.mensaje})


@app.exception_handler(RequestValidationError)
def manejar_validacion(_: Request, error: RequestValidationError) -> JSONResponse:
    mensajes = map(lambda e: f"{'.'.join(map(str, e['loc'][1:])) or 'datos'}: {e['msg']}", error.errors())
    return JSONResponse(status_code=422, content={"detail": "; ".join(mensajes)})


@app.get("/", tags=["Estado"])
def estado() -> dict:
    return {"api": "RentaCar", "estado": "en línea", "documentacion": "/docs"}


list(map(app.include_router, routers))
