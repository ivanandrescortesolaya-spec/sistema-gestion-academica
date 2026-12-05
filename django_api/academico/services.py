from decimal import Decimal, ROUND_HALF_UP

from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404

from .errors import Conflicto
from .models import Aprendiz, Inscripcion, Persona, Profesor


def crear_rol(modelo, datos):
    datos_personales = datos.pop("persona")
    documento = datos_personales.pop("documento")
    persona, _ = Persona.objects.select_for_update().get_or_create(
        documento=documento, defaults=datos_personales
    )
    if any(getattr(persona, campo) != valor for campo, valor in datos_personales.items()):
        raise Conflicto("Los datos de la persona no coinciden.")
    return modelo.objects.create(persona=persona, **datos)


def actualizar_rol(rol, datos):
    persona = rol.persona
    datos_personales = datos.pop("persona", {})
    for campo, valor in datos_personales.items():
        setattr(persona, campo, valor)
    persona.save(update_fields=datos_personales.keys())

    for campo, valor in datos.items():
        setattr(rol, campo, valor)
    rol.save(update_fields=datos.keys())
    return rol


def eliminar_rol(rol):
    persona = rol.persona
    rol.delete()
    if not Profesor.objects.filter(persona=persona).exists() and not Aprendiz.objects.filter(
        persona=persona
    ).exists():
        persona.delete()


def bloquear_persona(rol):
    return get_object_or_404(Persona.objects.select_for_update(), pk=rol.persona_id)


def inscripcion_activa(inscripcion_id):
    inscripcion = get_object_or_404(Inscripcion.objects.select_for_update(), pk=inscripcion_id)
    if inscripcion.estado != Inscripcion.Estado.ACTIVA:
        raise Conflicto("La inscripción debe estar activa.")
    return inscripcion


def redondear(valor):
    return valor.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def resultado_academico(cantidad, suma):
    if cantidad < 3:
        return None, "Pendiente"
    promedio = redondear(suma / cantidad)
    return promedio, "Aprobado" if promedio >= 3 else "Reprobado"


def promedio_inscripcion(inscripcion):
    valores = inscripcion.calificaciones.aggregate(cantidad=Count("pk"), suma=Sum("nota"))
    promedio, estado = resultado_academico(**valores)
    return {"inscripcion": inscripcion.codigo, "promedio": promedio, "estado": estado}


def rendimiento(inscripcion):
    calificaciones = sorted(inscripcion.calificaciones.all(), key=lambda nota: nota.pk)
    notas = [calificacion.nota for calificacion in calificaciones]
    promedio, estado = resultado_academico(len(notas), sum(notas))
    return {
        "inscripcion": inscripcion.codigo,
        "aprendiz": inscripcion.aprendiz.persona.nombre,
        "curso": inscripcion.curso.nombre,
        "notas": notas,
        "promedio": promedio,
        "estado": estado,
    }


def consultar_rendimiento(inscripciones):
    return [
        rendimiento(inscripcion)
        for inscripcion in inscripciones.select_related("aprendiz__persona", "curso")
        .prefetch_related("calificaciones").order_by("pk")
    ]


def reporte_textual(datos):
    if not datos["calificaciones"]:
        return "No hay calificaciones registradas"

    lineas = [
        "========== REPORTE DE CALIFICACIONES ==========",
        f"Total de calificaciones: {datos['total_calificaciones']}",
        f"Promedio general: {datos['promedio_general']:.2f}",
        f"Nota más alta: {datos['nota_maxima']:.2f}",
        f"Nota más baja: {datos['nota_minima']:.2f}",
        "",
        "DETALLE DE CALIFICACIONES",
    ]
    for calificacion in datos["calificaciones"]:
        inscripcion = calificacion.inscripcion
        lineas.extend((
            f"Código: {calificacion.codigo}",
            f"Aprendiz: {inscripcion.aprendiz.persona.nombre}",
            f"Curso: {inscripcion.curso.nombre}",
            f"Nota: {calificacion.nota:.2f}",
            f"Fecha: {calificacion.fecha}",
            "----------------------------------------",
        ))
    return "\n".join(lineas)
