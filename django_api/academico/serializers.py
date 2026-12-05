import re
from collections.abc import Mapping
from decimal import Decimal

from django.core.validators import RegexValidator
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from .models import (
    CODIGO, DOCUMENTO, TELEFONO, Aprendiz, Calificacion, Curso, Inscripcion, Modalidad, Profesor,
)
from .services import actualizar_rol, crear_rol, inscripcion_activa

MAX_ENTERO = 2**32 - 1


class Texto(serializers.CharField):
    def to_internal_value(self, data):
        if not isinstance(data, str):
            self.fail("invalid")
        return super().to_internal_value(data)


class Entero(serializers.IntegerField):
    def to_internal_value(self, data):
        if type(data) is not int:
            self.fail("invalid")
        return super().to_internal_value(data)


@extend_schema_field({
    "oneOf": [
        {"type": "string", "pattern": DOCUMENTO.replace(r"\Z", "$")},
        {"type": "integer", "minimum": 1, "maximum": 10**20 - 1},
    ],
})
class Documento(serializers.RegexField):
    def __init__(self, **kwargs):
        super().__init__(DOCUMENTO, max_length=20, trim_whitespace=False, **kwargs)

    def to_internal_value(self, data):
        if type(data) is int:
            data = str(data)
        if not isinstance(data, str):
            self.fail("invalid")
        return super().to_internal_value(data)


class Codigo(serializers.RegexField):
    def __init__(self, **kwargs):
        super().__init__(CODIGO, max_length=30, **kwargs)

    def to_internal_value(self, data):
        if not isinstance(data, str):
            self.fail("invalid")
        return super().to_internal_value(data)


class Fecha(serializers.DateField):
    def to_internal_value(self, value):
        if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
            raise serializers.ValidationError("La fecha debe tener formato AAAA-MM-DD.")
        fecha = super().to_internal_value(value)
        if fecha.year < 1000:
            raise serializers.ValidationError("La fecha debe ser del año 1000 o posterior.")
        return fecha


@extend_schema_field({"type": "number", "minimum": 0, "maximum": 5, "multipleOf": 0.01})
class Nota(serializers.DecimalField):
    def __init__(self, **kwargs):
        super().__init__(
            max_digits=3, decimal_places=2, min_value=0, max_value=5,
            coerce_to_string=False, **kwargs,
        )

    def to_internal_value(self, data):
        if type(data) not in (int, Decimal):
            self.fail("invalid")
        nota = Decimal(data)
        if not nota.is_finite():
            self.fail("invalid")
        if self.max_value is not None and nota > self.max_value:
            self.fail("max_value", max_value=self.max_value)
        if self.min_value is not None and nota < self.min_value:
            self.fail("min_value", min_value=self.min_value)
        con_dos_decimales = nota.quantize(Decimal("0.01"))
        if nota != con_dos_decimales:
            self.fail("max_decimal_places", max_decimal_places=2)
        return con_dos_decimales


class Escritura(serializers.Serializer):
    def to_internal_value(self, data):
        if isinstance(data, Mapping):
            desconocidos = data.keys() - self.fields.keys()
            if desconocidos:
                raise serializers.ValidationError({
                    campo: ["Campo no permitido."] for campo in sorted(desconocidos)
                })
        return super().to_internal_value(data)


class PersonaLectura(serializers.Serializer):
    documento = serializers.CharField(source="persona.documento")
    nombre = serializers.CharField(source="persona.nombre")
    edad = serializers.IntegerField(source="persona.edad")


class ProfesorLectura(PersonaLectura):
    codigo = serializers.IntegerField()
    profesion = serializers.CharField()
    especialidad = serializers.CharField()


class AprendizLectura(PersonaLectura):
    telefono = serializers.CharField()
    correo = serializers.EmailField()
    direccion = serializers.CharField()


class RolEdicion(Escritura):
    nombre = Texto(max_length=150, source="persona.nombre")
    edad = Entero(min_value=0, max_value=MAX_ENTERO, source="persona.edad")

    def update(self, instance, validated_data):
        return actualizar_rol(instance, validated_data)


class ProfesorEdicion(RolEdicion):
    codigo = Entero(min_value=1, max_value=MAX_ENTERO)
    profesion = Texto(max_length=100)
    especialidad = Texto(max_length=100)


class ProfesorAlta(ProfesorEdicion):
    documento = Documento(source="persona.documento")

    def create(self, validated_data):
        return crear_rol(Profesor, validated_data)


class AprendizEdicion(RolEdicion):
    telefono = Texto(max_length=20, validators=[RegexValidator(TELEFONO)])
    correo = serializers.EmailField(max_length=254)
    direccion = Texto(max_length=200)


class AprendizAlta(AprendizEdicion):
    documento = Documento(source="persona.documento")

    def create(self, validated_data):
        return crear_rol(Aprendiz, validated_data)


class ModalidadLectura(serializers.ModelSerializer):
    class Meta:
        model = Modalidad
        fields = ("id", "nombre", "descripcion")


class ModalidadEscritura(Escritura):
    nombre = Texto(max_length=50)
    descripcion = Texto(max_length=255, required=False, allow_blank=True)

    def create(self, validated_data):
        return Modalidad.objects.create(**validated_data)

    def update(self, instance, validated_data):
        return actualizar_campos(instance, validated_data)


class CursoLectura(serializers.ModelSerializer):
    modalidad = serializers.CharField(source="modalidad.nombre")
    profesor = ProfesorLectura(allow_null=True)

    class Meta:
        model = Curso
        fields = ("codigo", "nombre", "descripcion", "duracion_horas", "modalidad", "profesor")


class CursoEdicion(Escritura):
    nombre = Texto(max_length=150)
    descripcion = Texto(max_length=16000)
    duracion_horas = Entero(min_value=1, max_value=MAX_ENTERO)
    modalidad = Texto(max_length=50)

    def validate_modalidad(self, nombre):
        try:
            return Modalidad.objects.get(nombre=nombre)
        except Modalidad.DoesNotExist:
            raise serializers.ValidationError("La modalidad no existe.")

    def update(self, instance, validated_data):
        return actualizar_campos(instance, validated_data)


class CursoAlta(CursoEdicion):
    codigo = Codigo()

    def create(self, validated_data):
        return Curso.objects.create(**validated_data)


class AsignarProfesor(Escritura):
    documento = Documento()


class InscripcionLectura(serializers.ModelSerializer):
    aprendiz = AprendizLectura()
    curso = CursoLectura()

    class Meta:
        model = Inscripcion
        fields = ("codigo", "aprendiz", "curso", "fecha_inscripcion", "estado")


class InscripcionAlta(Escritura):
    codigo = Codigo()
    documento_aprendiz = Documento(source="aprendiz")
    codigo_curso = Codigo(source="curso")
    fecha_inscripcion = Fecha(default=timezone.localdate)

    def validate_documento_aprendiz(self, documento):
        return get_object_or_404(Aprendiz, persona__documento=documento)

    def validate_codigo_curso(self, codigo):
        return get_object_or_404(Curso, codigo=codigo)

    def create(self, validated_data):
        return Inscripcion.objects.create(**validated_data)


class InscripcionEdicion(Escritura):
    fecha_inscripcion = Fecha()

    def update(self, instance, validated_data):
        return actualizar_campos(instance, validated_data)


class CambiarEstado(Escritura):
    estado = serializers.ChoiceField(
        choices=[Inscripcion.Estado.CANCELADA, Inscripcion.Estado.FINALIZADA]
    )


class CalificacionLectura(serializers.ModelSerializer):
    inscripcion = InscripcionLectura()
    nota = Nota()

    class Meta:
        model = Calificacion
        fields = ("codigo", "inscripcion", "nota", "fecha")


class CalificacionAlta(Escritura):
    codigo = Codigo()
    codigo_inscripcion = Codigo(source="inscripcion")
    nota = Nota()
    fecha = Fecha(default=timezone.localdate)

    def validate_codigo_inscripcion(self, codigo):
        return get_object_or_404(Inscripcion, codigo=codigo)

    def create(self, validated_data):
        inscripcion_activa(validated_data["inscripcion"].pk)
        return Calificacion.objects.create(**validated_data)


class CalificacionEdicion(Escritura):
    nota = Nota()

    def update(self, instance, validated_data):
        return actualizar_campos(instance, validated_data)


class PromedioLectura(serializers.Serializer):
    inscripcion = serializers.CharField()
    promedio = serializers.FloatField(allow_null=True)
    estado = serializers.ChoiceField(choices=("Pendiente", "Aprobado", "Reprobado"))


class RendimientoLectura(PromedioLectura):
    aprendiz = serializers.CharField()
    curso = serializers.CharField()
    notas = serializers.ListField(child=serializers.FloatField())


class CursoConAprendices(serializers.Serializer):
    curso = CursoLectura()
    aprendices = AprendizLectura(many=True)


class ResumenLectura(serializers.Serializer):
    profesores = serializers.IntegerField()
    aprendices = serializers.IntegerField()
    cursos = serializers.IntegerField()
    inscripciones = serializers.IntegerField()
    calificaciones = serializers.IntegerField()


class ReporteCalificacionesLectura(serializers.Serializer):
    reporte = serializers.CharField()
    total_calificaciones = serializers.IntegerField()
    promedio_general = serializers.FloatField(allow_null=True)
    nota_maxima = serializers.FloatField(allow_null=True)
    nota_minima = serializers.FloatField(allow_null=True)
    calificaciones = CalificacionLectura(many=True)


class SaludLectura(serializers.Serializer):
    estado = serializers.CharField()
    version = serializers.CharField()
    servicio = serializers.CharField()


def actualizar_campos(instance, datos):
    for campo, valor in datos.items():
        setattr(instance, campo, valor)
    instance.save(update_fields=datos.keys())
    return instance
