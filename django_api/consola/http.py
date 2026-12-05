import json
from decimal import Decimal, InvalidOperation
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .errores import ErrorAPI, ErrorCliente, RespuestaInesperada


class SinRedirecciones(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def codificar_datos(datos):
    # Las notas salen como números JSON exactos para que Django las lea como Decimal.
    pares = []
    for clave, valor in datos.items():
        numero = str(valor) if isinstance(valor, Decimal) else json.dumps(valor, ensure_ascii=False, allow_nan=False)
        pares.append(f"{json.dumps(clave)}: {numero}")
    return ("{" + ", ".join(pares) + "}").encode("utf-8")


def leer_respuesta(contenido):
    try:
        datos = json.loads(contenido.decode("utf-8"), parse_float=Decimal)
    except (ValueError, RecursionError, InvalidOperation):
        return None
    if (not isinstance(datos, dict) or type(datos.get("exito")) is not bool
            or not isinstance(datos.get("mensaje"), str) or "datos" not in datos):
        return None
    return datos


class ClienteHTTP:
    def __init__(self, url_base, timeout=10, abrir=None):
        self.url_base = url_base.rstrip("/")
        self.timeout = timeout
        self.abrir = abrir if abrir is not None else build_opener(SinRedirecciones()).open

    def solicitar(self, metodo, ruta, datos=None):
        headers = {"Accept": "application/json"}
        cuerpo = None
        if datos is not None:
            cuerpo = codificar_datos(datos)
            headers["Content-Type"] = "application/json"
        peticion = Request(self.url_base + ruta, data=cuerpo, headers=headers, method=metodo)
        try:
            try:
                with self.abrir(peticion, timeout=self.timeout) as respuesta:
                    estado = respuesta.status
                    contenido = respuesta.read()
            except HTTPError as error:
                with error:
                    estado = error.code
                    contenido = error.read()
        except URLError as error:
            if isinstance(error.reason, TimeoutError):
                raise ErrorCliente("Se agotó el tiempo de espera de la API.") from error
            raise ErrorCliente("No se pudo conectar con la API. Comprueba la URL y que Django esté ejecutándose.") from error
        except TimeoutError as error:
            raise ErrorCliente("Se agotó el tiempo de espera de la API.") from error
        except (OSError, HTTPException) as error:
            raise ErrorCliente("La conexión con la API se interrumpió.") from error

        resultado = leer_respuesta(contenido)
        if not 200 <= estado < 300:
            if resultado is not None and not resultado["exito"]:
                raise ErrorAPI(estado, resultado["mensaje"], resultado.get("errores"))
            raise ErrorAPI(estado, "La API no devolvió un mensaje de error válido.")
        if resultado is None or not resultado["exito"]:
            raise RespuestaInesperada("La API devolvió una respuesta inesperada.")
        return resultado["datos"]
