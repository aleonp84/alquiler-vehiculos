# Nombre: Reinaldo Ernesto Rojas Castellanos
# No. de cuenta: 20241001110

import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv


class Configuracion:
    def __init__(self):
        load_dotenv(Path(__file__).resolve().parent.parent / ".env")
        self.__url = os.getenv("SUPABASE_URL", "")
        self.__clave = os.getenv("SUPABASE_KEY", "")
        self.__origenes = [o.strip() for o in os.getenv("ORIGENES_PERMITIDOS", "*").split(",") if o.strip()]

    @property
    def url(self) -> str:
        return self.__url

    @property
    def clave(self) -> str:
        return self.__clave

    @property
    def origenes(self) -> list[str]:
        return list(self.__origenes)


@lru_cache
def configuracion() -> Configuracion:
    return Configuracion()
