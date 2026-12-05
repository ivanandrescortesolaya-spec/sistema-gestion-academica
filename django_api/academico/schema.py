from drf_spectacular.openapi import AutoSchema
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter

from .models import CODIGO, DOCUMENTO


class EsquemaAcademico(AutoSchema):
    def get_response_serializers(self):
        if getattr(self.view, "action", None) in ("create", "update", "partial_update"):
            return self.view.serializer_class
        return super().get_response_serializers()

    def get_override_parameters(self):
        parametros = super().get_override_parameters()
        for nombre, patron in (("documento", DOCUMENTO), ("codigo", CODIGO)):
            if f"{{{nombre}}}" in self.path:
                parametros.append(OpenApiParameter(
                    name=nombre, type=OpenApiTypes.STR,
                    location=OpenApiParameter.PATH,
                    required=True, pattern=patron.replace(r"\Z", "$"),
                ))
        return parametros


def documentar_respuestas(result, **kwargs):
    error = {
        "type": "object",
        "required": ["exito", "mensaje", "datos"],
        "properties": {
            "exito": {"type": "boolean", "enum": [False]},
            "mensaje": {"type": "string"},
            "datos": {"nullable": True, "enum": [None]},
            "errores": {"type": "object", "additionalProperties": True},
        },
    }
    result.setdefault("components", {}).setdefault("schemas", {})["ErrorAcademico"] = error

    result["paths"] = {
        ruta.rstrip("/") if ruta.startswith("/api/v1/") else ruta: operaciones
        for ruta, operaciones in result["paths"].items()
    }
    for ruta, operaciones in result["paths"].items():
        if not ruta.startswith("/api/v1/"):
            continue
        for metodo, operacion in operaciones.items():
            respuestas = operacion["responses"]
            if metodo == "delete":
                respuestas["200"] = respuestas.pop("204", {"description": "Eliminación exitosa"})
            for codigo, respuesta in respuestas.items():
                if not codigo.startswith("2"):
                    continue
                contenido = respuesta.setdefault("content", {}).setdefault("application/json", {})
                datos = contenido.get("schema", {"nullable": True, "enum": [None]})
                contenido["schema"] = {
                    "type": "object",
                    "required": ["exito", "mensaje", "datos"],
                    "properties": {
                        "exito": {"type": "boolean", "enum": [True]},
                        "mensaje": {"type": "string"},
                        "datos": datos,
                    },
                }
            errores = {}
            alta_con_referencia = metodo == "post" and ruta.endswith(("/inscripciones", "/calificaciones"))
            if "{" in ruta or alta_con_referencia:
                errores["404"] = "Recurso no encontrado."
            if "{documento}" in ruta or "{codigo}" in ruta:
                errores["422"] = "Identificador inválido."
            if ruta != "/api/v1/salud":
                errores["503"] = "Base de datos temporalmente no disponible."
            if metodo in ("post", "put", "patch", "delete"):
                errores.update({
                    "400": "Solicitud mal formada.",
                    "413": "El contenido JSON supera 1 MiB.",
                    "415": "La solicitud requiere application/json.",
                    "409": "Conflicto con el estado o la integridad de los datos.",
                    "422": "Datos inválidos.",
                })
            if ruta.endswith("/promedio"):
                errores["422"] = "Identificador inválido o menos de tres calificaciones."
            for codigo, descripcion in errores.items():
                respuestas[codigo] = {
                    "description": descripcion,
                    "content": {"application/json": {"schema": {
                        "$ref": "#/components/schemas/ErrorAcademico",
                    }}},
                }
    return result
