from django.db import transaction
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.exceptions import NotFound, ParseError, ValidationError
from rest_framework.response import Response

from . import serializers
from .models import Aprendiz, Calificacion, Curso, Inscripcion, Modalidad, Profesor
from .services import (
    bloquear_persona,
    consultar_rendimiento,
    eliminar_rol,
    inscripcion_activa,
    promedio_inscripcion,
    redondear,
    rendimiento,
    reporte_textual,
)

CURSOS = Curso.objects.select_related("modalidad", "profesor__persona")
INSCRIPCIONES = Inscripcion.objects.select_related(
    "aprendiz__persona", "curso__modalidad", "curso__profesor__persona"
)
CALIFICACIONES = Calificacion.objects.select_related(
    "inscripcion__aprendiz__persona",
    "inscripcion__curso__modalidad",
    "inscripcion__curso__profesor__persona",
)
APRENDICES = Aprendiz.objects.select_related("persona")


def respuesta(datos, codigo=status.HTTP_200_OK, headers=None):
    return Response(
        {"exito": True, "mensaje": "Operación exitosa", "datos": datos},
        status=codigo,
        headers={"Cache-Control": "no-store", **(headers or {})},
    )


def listado(serializer, objetos):
    return respuesta(serializer(objetos.order_by("pk"), many=True).data)


class RecursoAcademico(viewsets.GenericViewSet):
    http_method_names = ["get", "post", "put", "patch", "delete", "head", "options"]
    serializador_alta = None
    serializador_edicion = None
    campo_identificador = None

    def list(self, request, *args, **kwargs):
        return listado(self.get_serializer_class(), self.get_queryset())

    def retrieve(self, request, *args, **kwargs):
        return respuesta(self.get_serializer(self.get_object()).data)

    def get_serializer_class(self):
        if self.action == "create":
            return self.serializador_alta
        if self.action in ("update", "partial_update"):
            return self.serializador_edicion
        return super().get_serializer_class()

    def get_object(self):
        if self.campo_identificador is not None:
            parametro = self.lookup_url_kwarg or self.lookup_field
            try:
                self.kwargs[parametro] = self.campo_identificador().run_validation(self.kwargs[parametro])
            except ValidationError as error:
                raise ValidationError({parametro: error.detail}) from error
        return super().get_object()

    def validar(self, serializer, **kwargs):
        if self.request.method in ("POST", "PUT", "PATCH") and self.request.stream is None:
            raise ParseError("El cuerpo de la solicitud es obligatorio.")
        entrada = serializer(data=self.request.data, **kwargs)
        entrada.is_valid(raise_exception=True)
        return entrada

    def representar(self, obj):
        return self.serializer_class(obj, context=self.get_serializer_context()).data

    def valor_ruta(self, obj):
        return str(getattr(obj, self.lookup_field))

    def bloquear(self, obj):
        return get_object_or_404(type(obj).objects.select_for_update(), pk=obj.pk)

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        objeto = self.validar(self.get_serializer_class()).save()
        ubicacion = self.reverse_action("detail", args=[self.valor_ruta(objeto)])
        return respuesta(self.representar(objeto), status.HTTP_201_CREATED, {"Location": ubicacion})

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        objeto = self.bloquear(self.get_object())
        entrada = self.validar(self.get_serializer_class(), instance=objeto)
        return respuesta(self.representar(entrada.save()))

    def perform_destroy(self, instance):
        instance.delete()

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        self.validar(serializers.Escritura)
        self.perform_destroy(self.bloquear(self.get_object()))
        return respuesta(None)


class RolViewSet(RecursoAcademico):
    lookup_field = "persona__documento"
    lookup_url_kwarg = "documento"
    lookup_value_regex = r"[^/]+"
    campo_identificador = serializers.Documento
    http_method_names = ["get", "post", "put", "delete", "head", "options"]

    def valor_ruta(self, obj):
        return obj.persona.documento

    def bloquear(self, obj):
        persona = bloquear_persona(obj)
        rol = super().bloquear(obj)
        rol.persona = persona
        return rol

    def perform_destroy(self, instance):
        eliminar_rol(instance)


class ProfesorViewSet(RolViewSet):
    queryset = Profesor.objects.select_related("persona")
    serializer_class = serializers.ProfesorLectura
    serializador_alta = serializers.ProfesorAlta
    serializador_edicion = serializers.ProfesorEdicion

    @extend_schema(responses=serializers.CursoLectura(many=True))
    @action(detail=True)
    def cursos(self, request, documento):
        return listado(serializers.CursoLectura, CURSOS.filter(profesor=self.get_object()))

    @extend_schema(responses=serializers.CursoConAprendices(many=True))
    @action(detail=True)
    def aprendices(self, request, documento):
        cursos = CURSOS.filter(profesor=self.get_object()).prefetch_related(
            Prefetch(
                "inscripciones",
                queryset=Inscripcion.objects.select_related("aprendiz__persona").order_by("pk"),
            )
        ).order_by("pk")
        datos = [
            {"curso": curso, "aprendices": [i.aprendiz for i in curso.inscripciones.all()]}
            for curso in cursos
        ]
        return respuesta(serializers.CursoConAprendices(datos, many=True).data)


class ConsultasInscripciones:
    def inscripciones_relacionadas(self):
        return self.get_object().inscripciones.all()

    @extend_schema(responses=serializers.InscripcionLectura(many=True))
    @action(detail=True)
    def inscripciones(self, request, **kwargs):
        inscripciones = INSCRIPCIONES.filter(pk__in=self.inscripciones_relacionadas())
        return listado(serializers.InscripcionLectura, inscripciones)

    @extend_schema(responses=serializers.CalificacionLectura(many=True))
    @action(detail=True)
    def calificaciones(self, request, **kwargs):
        calificaciones = CALIFICACIONES.filter(inscripcion__in=self.inscripciones_relacionadas())
        return listado(serializers.CalificacionLectura, calificaciones)

    @extend_schema(responses=serializers.RendimientoLectura(many=True))
    @action(detail=True)
    def rendimiento(self, request, **kwargs):
        datos = consultar_rendimiento(self.inscripciones_relacionadas())
        return respuesta(serializers.RendimientoLectura(datos, many=True).data)


class AprendizViewSet(ConsultasInscripciones, RolViewSet):
    queryset = APRENDICES
    serializer_class = serializers.AprendizLectura
    serializador_alta = serializers.AprendizAlta
    serializador_edicion = serializers.AprendizEdicion

    @extend_schema(responses=serializers.CursoLectura(many=True))
    @action(detail=True)
    def cursos(self, request, documento):
        return listado(serializers.CursoLectura, CURSOS.filter(inscripciones__aprendiz=self.get_object()))


class ModalidadViewSet(RecursoAcademico):
    queryset = Modalidad.objects.all()
    serializer_class = serializers.ModalidadLectura
    serializador_alta = serializers.ModalidadEscritura
    serializador_edicion = serializers.ModalidadEscritura
    lookup_value_regex = r"[1-9][0-9]{0,18}"
    http_method_names = ["get", "post", "put", "delete", "head", "options"]


class RecursoConCodigo(RecursoAcademico):
    lookup_field = "codigo"
    lookup_value_regex = r"[^/]+"
    campo_identificador = serializers.Codigo


class CursoViewSet(ConsultasInscripciones, RecursoConCodigo):
    queryset = CURSOS
    serializer_class = serializers.CursoLectura
    serializador_alta = serializers.CursoAlta
    serializador_edicion = serializers.CursoEdicion
    http_method_names = ["get", "post", "put", "delete", "head", "options"]

    @extend_schema(request=serializers.AsignarProfesor, responses=serializers.CursoLectura)
    @action(detail=True, methods=["put"], url_path="profesor")
    @transaction.atomic
    def asignar_profesor(self, request, codigo):
        curso = self.bloquear(self.get_object())
        entrada = self.validar(serializers.AsignarProfesor)
        curso.profesor = get_object_or_404(
            Profesor.objects.select_related("persona"),
            persona__documento=entrada.validated_data["documento"],
        )
        curso.save(update_fields=["profesor"])
        return respuesta(self.representar(curso))

    @extend_schema(responses=serializers.AprendizLectura(many=True))
    @action(detail=True)
    def aprendices(self, request, codigo):
        return listado(serializers.AprendizLectura, APRENDICES.filter(inscripciones__curso=self.get_object()))


class InscripcionViewSet(RecursoConCodigo):
    queryset = INSCRIPCIONES
    serializer_class = serializers.InscripcionLectura
    serializador_alta = serializers.InscripcionAlta
    serializador_edicion = serializers.InscripcionEdicion

    def get_queryset(self):
        if self.action == "promedio":
            return Inscripcion.objects.only("id", "codigo")
        return super().get_queryset()

    def bloquear(self, obj):
        return inscripcion_activa(obj.pk)

    @extend_schema(request=serializers.CambiarEstado, responses=serializers.InscripcionLectura)
    @action(detail=True, methods=["patch"], url_path="estado")
    @transaction.atomic
    def cambiar_estado(self, request, codigo):
        inscripcion = self.bloquear(self.get_object())
        entrada = self.validar(serializers.CambiarEstado)
        inscripcion.estado = entrada.validated_data["estado"]
        inscripcion.save(update_fields=["estado"])
        return respuesta(self.representar(inscripcion))

    @extend_schema(responses=serializers.CalificacionLectura(many=True))
    @action(detail=True)
    def calificaciones(self, request, codigo):
        return listado(serializers.CalificacionLectura, CALIFICACIONES.filter(inscripcion=self.get_object()))

    @extend_schema(responses=serializers.RendimientoLectura)
    @action(detail=True)
    def rendimiento(self, request, codigo):
        return respuesta(serializers.RendimientoLectura(rendimiento(self.get_object())).data)

    @extend_schema(responses=serializers.PromedioLectura)
    @action(detail=True)
    def promedio(self, request, codigo):
        datos = promedio_inscripcion(self.get_object())
        if datos["promedio"] is None:
            raise ValidationError({"promedio": "Se necesitan al menos tres calificaciones."})
        return respuesta(serializers.PromedioLectura(datos).data)


class CalificacionViewSet(RecursoConCodigo):
    queryset = CALIFICACIONES
    serializer_class = serializers.CalificacionLectura
    serializador_alta = serializers.CalificacionAlta
    serializador_edicion = serializers.CalificacionEdicion
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def partial_update(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)

    def bloquear(self, obj):
        inscripcion = inscripcion_activa(obj.inscripcion_id)
        calificacion = super().bloquear(obj)
        calificacion.inscripcion = inscripcion
        return calificacion


@extend_schema(responses=serializers.SaludLectura)
@api_view(["GET"])
def salud(request):
    return respuesta({
        "estado": "operativo", "version": "v1", "servicio": "Sistema de Gestión Académica"
    })


@extend_schema(responses=serializers.ResumenLectura)
@api_view(["GET"])
def resumen(request):
    return respuesta({
        "profesores": Profesor.objects.count(),
        "aprendices": Aprendiz.objects.count(),
        "cursos": Curso.objects.count(),
        "inscripciones": Inscripcion.objects.count(),
        "calificaciones": Calificacion.objects.count(),
    })


@extend_schema(responses=serializers.ReporteCalificacionesLectura)
@api_view(["GET"])
def reporte_calificaciones(request):
    calificaciones = list(CALIFICACIONES.order_by("pk"))
    notas = [calificacion.nota for calificacion in calificaciones]
    datos = {
        "total_calificaciones": len(notas),
        "promedio_general": redondear(sum(notas) / len(notas)) if notas else None,
        "nota_maxima": max(notas, default=None),
        "nota_minima": min(notas, default=None),
        "calificaciones": calificaciones,
    }
    datos["reporte"] = reporte_textual(datos)
    return respuesta(serializers.ReporteCalificacionesLectura(datos).data)


@extend_schema(exclude=True)
@api_view(["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"])
def ruta_desconocida(request):
    raise NotFound()
