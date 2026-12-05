from dataclasses import dataclass


@dataclass(frozen=True)
class Referencia:
    recurso: str
    clave: str


@dataclass(frozen=True)
class Campo:
    clave: str
    etiqueta: str
    tipo: str = "texto"
    opcional: bool = False
    referencia: Referencia | None = None


@dataclass(frozen=True)
class Accion:
    titulo: str
    metodo: str
    ruta: str
    salida: str
    campos: tuple[Campo, ...] = ()
    valores: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class Menu:
    titulo: str
    opciones: tuple["Menu | Accion", ...]


DOC = Campo("documento", "Documento")
COD = Campo("codigo", "Código")
FECHA = Campo("fecha_inscripcion", "Fecha de inscripción (AAAA-MM-DD)")
NOTA = Campo("nota", "Nota", "decimal")
PERSONA = (
    Campo("nombre", "Nombre"),
    Campo("edad", "Edad", "entero"),
)
PROFESOR = PERSONA + (
    Campo("codigo", "Código profesional", "entero"),
    Campo("profesion", "Profesión"),
    Campo("especialidad", "Especialidad"),
)
APRENDIZ = PERSONA + (
    Campo("telefono", "Teléfono"),
    Campo("correo", "Correo"),
    Campo("direccion", "Dirección"),
)
CURSO = (
    Campo("nombre", "Nombre"),
    Campo("descripcion", "Descripción"),
    Campo("duracion_horas", "Duración en horas", "entero"),
    Campo("modalidad", "Modalidad", referencia=Referencia("modalidades", "nombre")),
)
MODALIDAD = (
    Campo("nombre", "Nombre"),
    Campo("descripcion", "Descripción", opcional=True),
)
INSCRIPCION = (
    COD,
    Campo("documento_aprendiz", "Aprendiz", referencia=Referencia("aprendices", "documento")),
    Campo("codigo_curso", "Curso", referencia=Referencia("cursos", "codigo")),
    Campo("fecha_inscripcion", FECHA.etiqueta, opcional=True),
)
CALIFICACION = (
    COD,
    Campo("codigo_inscripcion", "Inscripción", referencia=Referencia("inscripciones", "codigo")),
    NOTA,
    Campo("fecha", "Fecha de calificación (AAAA-MM-DD)", opcional=True),
)


def crud(recurso, singular, campos_alta, campos_edicion, consulta=None):
    ruta = f"/{recurso}"
    detalle = ruta + "/{id}"
    metodo = "PATCH" if recurso == "calificaciones" else "PUT"
    verbo = "Modificar" if metodo == "PATCH" else "Actualizar"
    return (
        Accion(f"Registrar {singular}", "POST", ruta, recurso, campos_alta),
        Accion(f"Listar {recurso}", "GET", ruta, recurso),
        Accion(consulta or f"Buscar {singular}", "GET", detalle, recurso),
        Accion(f"{verbo} {singular}", metodo, detalle, recurso, campos_edicion),
        Accion(f"Eliminar {singular}", "DELETE", detalle, recurso),
    )


RENDIMIENTO_APRENDIZ = Accion("Rendimiento por aprendiz", "GET", "/aprendices/{id}/rendimiento", "rendimiento")
RENDIMIENTO_CURSO = Accion("Rendimiento por curso", "GET", "/cursos/{id}/rendimiento", "rendimiento")
RENDIMIENTO_INSCRIPCION = Accion("Rendimiento por inscripción", "GET", "/inscripciones/{id}/rendimiento", "rendimiento")
PROMEDIO_INSCRIPCION = Accion("Promedio por inscripción", "GET", "/inscripciones/{id}/promedio", "promedio")
REPORTE = "/reportes/calificaciones"


MENU_PRINCIPAL = Menu("SISTEMA DE GESTIÓN ACADÉMICA", (
    Menu("Gestión de profesores", (
        *crud("profesores", "profesor", (DOC, *PROFESOR), PROFESOR, "Buscar por documento"),
        Accion("Consultar cursos asignados", "GET", "/profesores/{id}/cursos", "cursos"),
        Accion("Consultar aprendices asociados", "GET", "/profesores/{id}/aprendices", "grupos"),
    )),
    Menu("Gestión de aprendices", (
        *crud("aprendices", "aprendiz", (DOC, *APRENDIZ), APRENDIZ),
        Accion("Consultar cursos", "GET", "/aprendices/{id}/cursos", "cursos"),
        Accion("Consultar inscripciones", "GET", "/aprendices/{id}/inscripciones", "inscripciones"),
        Accion("Consultar calificaciones", "GET", "/aprendices/{id}/calificaciones", "calificaciones"),
        RENDIMIENTO_APRENDIZ,
    )),
    Menu("Gestión de cursos", (
        *crud("cursos", "curso", (COD, *CURSO), CURSO),
        Accion("Asignar o cambiar profesor responsable", "PUT", "/cursos/{id}/profesor", "cursos",
               (Campo("documento", "Profesor", referencia=Referencia("profesores", "documento")),)),
        Accion("Consultar aprendices inscritos", "GET", "/cursos/{id}/aprendices", "aprendices"),
        Accion("Consultar inscripciones", "GET", "/cursos/{id}/inscripciones", "inscripciones"),
        Accion("Consultar calificaciones", "GET", "/cursos/{id}/calificaciones", "calificaciones"),
        RENDIMIENTO_CURSO,
    )),
    Menu("Gestión de modalidades", crud("modalidades", "modalidad", MODALIDAD, MODALIDAD, "Consultar modalidad")),
    Menu("Gestión de inscripciones", (
        *crud("inscripciones", "inscripción", INSCRIPCION, (FECHA,)),
        Accion("Cancelar inscripción", "PATCH", "/inscripciones/{id}/estado", "inscripciones",
               valores=(("estado", "Cancelada"),)),
        Accion("Finalizar inscripción", "PATCH", "/inscripciones/{id}/estado", "inscripciones",
               valores=(("estado", "Finalizada"),)),
        Accion("Consultar calificaciones", "GET", "/inscripciones/{id}/calificaciones", "calificaciones"),
        PROMEDIO_INSCRIPCION,
        RENDIMIENTO_INSCRIPCION,
    )),
    Menu("Gestión de calificaciones", crud("calificaciones", "calificación", CALIFICACION, (NOTA,))),
    Menu("Rendimiento académico", (
        RENDIMIENTO_CURSO, RENDIMIENTO_APRENDIZ, RENDIMIENTO_INSCRIPCION, PROMEDIO_INSCRIPCION,
    )),
    Menu("Informes académicos", (
        Accion("Resumen general", "GET", "/reportes/resumen", "resumen"),
        Accion("Reporte completo de calificaciones", "GET", REPORTE, "reporte"),
        Accion("Promedio general", "GET", REPORTE, "promedio_general"),
        Accion("Nota máxima obtenida", "GET", REPORTE, "nota_maxima"),
        Accion("Nota mínima obtenida", "GET", REPORTE, "nota_minima"),
        RENDIMIENTO_CURSO, RENDIMIENTO_APRENDIZ, RENDIMIENTO_INSCRIPCION,
    )),
    Accion("Estado de la API", "GET", "/salud", "salud"),
))
