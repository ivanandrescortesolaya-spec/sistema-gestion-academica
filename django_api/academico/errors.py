from django.db import IntegrityError, OperationalError
from django.db.models import ProtectedError
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.views import exception_handler


class Conflicto(APIException):
    status_code = 409
    default_detail = "La operación entra en conflicto con los datos existentes."
    default_code = "conflicto"


def respuesta_error(exc, context):
    if isinstance(exc, ProtectedError):
        exc = Conflicto("El recurso tiene registros dependientes.")
    elif isinstance(exc, IntegrityError) and exc.args[0] in (1062, 1451, 1452):
        exc = Conflicto()
    elif isinstance(exc, OperationalError) and exc.args[0] in (1205, 1213):
        exc = Conflicto("Otra operación está modificando los mismos datos. Vuelve a intentarlo.")

    response = exception_handler(exc, context)
    if response is not None:
        if isinstance(exc, ValidationError):
            response.status_code = 422
            mensaje = "Los datos de la solicitud no son válidos."
        else:
            mensaje = response.data.get("detail", "No se pudo completar la operación.")
        response.data = {
            "exito": False,
            "mensaje": mensaje,
            "datos": None,
            **({"errores": response.data} if isinstance(exc, ValidationError) else {}),
        }
    return response
