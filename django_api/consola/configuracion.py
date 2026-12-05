import argparse
import os
from dataclasses import dataclass
from threading import TIMEOUT_MAX
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Configuracion:
    url: str
    timeout: float
    color: bool

    @classmethod
    def desde_argumentos(cls, argumentos=None):
        parser = argparse.ArgumentParser(description="Cliente de consola del Sistema de Gestión Académica")
        parser.add_argument("--url", default=os.getenv("ACADEMICO_API_URL", "http://127.0.0.1:8000/api/v1"),
                            help="URL base de la API, incluido /api/v1")
        parser.add_argument("--timeout", default=os.getenv("ACADEMICO_API_TIMEOUT", "10"),
                            help="Tiempo de espera de HTTP en segundos")
        parser.add_argument("--sin-color", action="store_true", help="Desactiva los colores de terminal")
        opciones = parser.parse_args(argumentos)
        try:
            partes = urlsplit(opciones.url)
            if (partes.scheme not in ("http", "https") or not partes.hostname or partes.username is not None
                    or partes.query or partes.fragment or not opciones.url.isascii()
                    or not opciones.url.isprintable() or any(c.isspace() for c in opciones.url)
                    or partes.port == 0):
                raise ValueError
        except ValueError:
            parser.error("La URL base debe ser HTTP o HTTPS, estar codificada en ASCII y tener un host válido, "
                         "sin credenciales ni consulta.")
        try:
            timeout = float(opciones.timeout)
            if not 0 < timeout <= TIMEOUT_MAX:
                raise ValueError
        except ValueError:
            parser.error(f"El tiempo de espera debe ser mayor que cero y de hasta {TIMEOUT_MAX:g} segundos.")
        return cls(opciones.url.rstrip("/"), timeout, not opciones.sin_color and "NO_COLOR" not in os.environ)
