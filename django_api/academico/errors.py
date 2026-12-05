from django.db import IntegrityError, OperationalError
from django.db.models import ProtectedError
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.views import exception_handler


class Conflicto(APIException):
    status_code = 409
    default_detail = "La operación entra en conflicto con los datos existentes."
    default_code = "conflicto"


class BaseNoDisponible(APIException):
    status_code = 503
    default_detail = "Base de datos temporalmente no disponible."
    default_code = "base_no_disponible"


def respuesta_error(exc, context):
    codigo_mysql = exc.args[0] if exc.args else None
    if isinstance(exc, ProtectedError):
        exc = Conflicto("El recurso tiene registros dependientes.")
    elif isinstance(exc, IntegrityError) and codigo_mysql in (1062, 1451, 1452):
        exc = Conflicto()
    elif isinstance(exc, OperationalError) and codigo_mysql in (1205, 1213):
        exc = Conflicto("Otra operación está modificando los mismos datos. Vuelve a intentarlo.")

    elif isinstance(exc, OperationalError) and codigo_mysql in (1040, 2002, 2003, 2006, 2013):
        exc = BaseNoDisponible()

    response = exception_handler(exc, context)
    if response is not None:
        response["Cache-Control"] = "no-store"
        if isinstance(exc, ValidationError):
            response.status_code = 422
            mensaje = "Los datos de la solicitud no son válidos."
        else:
            mensaje = (response.data or {}).get("detail", "No se pudo completar la operación.")
        response.data = {
            "exito": False,
            "mensaje": mensaje,
            "datos": None,
            **({"errores": response.data} if isinstance(exc, ValidationError) else {}),
        }
    return response
