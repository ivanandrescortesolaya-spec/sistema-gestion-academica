import json
from decimal import Decimal, InvalidOperation

from rest_framework.exceptions import APIException, ParseError
from rest_framework.parsers import JSONParser

MAXIMO_JSON = 1024 * 1024


class ContenidoDemasiadoGrande(APIException):
    status_code = 413
    default_detail = "La solicitud admite como máximo 1 MiB de contenido JSON."
    default_code = "contenido_demasiado_grande"


def objeto_json(pares):
    objeto = {}
    for clave, valor in pares:
        if clave in objeto:
            raise ParseError("El contenido JSON contiene campos duplicados.")
        objeto[clave] = valor
    return objeto


def rechazar_constante(valor):
    raise ParseError("El contenido JSON contiene un número no finito.")


class ObjetoJSONParser(JSONParser):
    def parse(self, stream, media_type=None, parser_context=None):
        contenido = stream.read(MAXIMO_JSON + 1)
        if len(contenido) > MAXIMO_JSON:
            raise ContenidoDemasiadoGrande()
        try:
            datos = json.loads(
                contenido.decode("utf-8"),
                object_pairs_hook=objeto_json,
                parse_constant=rechazar_constante,
                parse_float=Decimal,
            )
        except (ValueError, RecursionError, InvalidOperation) as error:
            raise ParseError("El contenido JSON no es válido.") from error
        if not isinstance(datos, dict):
            raise ParseError("El contenido JSON debe ser un objeto.")
        return datos
