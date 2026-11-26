# Nombre: Reinaldo Ernesto Rojas Castellanos
# No. de cuenta: 20241001110

from functools import lru_cache

from supabase import Client, create_client

from app.config import configuracion


@lru_cache
def cliente_db() -> Client:
    cfg = configuracion()
    if not cfg.url or not cfg.clave:
        raise RuntimeError("Configure SUPABASE_URL y SUPABASE_KEY en backend-python/.env")
    return create_client(cfg.url, cfg.clave)
