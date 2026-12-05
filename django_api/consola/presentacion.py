import shutil
import sys
from decimal import Decimal
from itertools import zip_longest
from textwrap import wrap

from .errores import RespuestaInesperada


COLUMNAS = {
    "profesores": (("Documento", "documento"), ("Nombre", "nombre"), ("Edad", "edad"),
                   ("Código", "codigo"), ("Profesión", "profesion"), ("Especialidad", "especialidad")),
    "aprendices": (("Documento", "documento"), ("Nombre", "nombre"), ("Edad", "edad"),
                   ("Teléfono", "telefono"), ("Correo", "correo"), ("Dirección", "direccion")),
    "cursos": (("Código", "codigo"), ("Nombre", "nombre"), ("Descripción", "descripcion"),
               ("Horas", "duracion_horas"), ("Modalidad", "modalidad"), ("Profesor", "profesor.nombre")),
    "modalidades": (("ID", "id"), ("Nombre", "nombre"), ("Descripción", "descripcion")),
    "inscripciones": (("Código", "codigo"), ("Aprendiz", "aprendiz.nombre"), ("Documento", "aprendiz.documento"),
                      ("Curso", "curso.codigo"), ("Fecha", "fecha_inscripcion"), ("Estado", "estado")),
    "calificaciones": (("Código", "codigo"), ("Inscripción", "inscripcion.codigo"),
                       ("Aprendiz", "inscripcion.aprendiz.nombre"), ("Curso", "inscripcion.curso.codigo"),
                       ("Nota", "nota"), ("Fecha", "fecha")),
    "rendimiento": (("Inscripción", "inscripcion"), ("Aprendiz", "aprendiz"), ("Curso", "curso"),
                    ("Notas", "notas"), ("Promedio", "promedio"), ("Estado", "estado")),
    "promedio": (("Inscripción", "inscripcion"), ("Promedio", "promedio"), ("Estado", "estado")),
}
RESUMEN = (
    ("Profesores", "profesores"), ("Aprendices", "aprendices"), ("Cursos", "cursos"),
    ("Inscripciones", "inscripciones"), ("Calificaciones", "calificaciones"),
)
METRICAS = (
    ("Total de calificaciones", "total_calificaciones"), ("Promedio general", "promedio_general"),
    ("Nota máxima", "nota_maxima"), ("Nota mínima", "nota_minima"),
)
SELECTORES = {
    "profesores": (("Documento", "documento"), ("Nombre", "nombre")),
    "aprendices": (("Documento", "documento"), ("Nombre", "nombre")),
    "modalidades": (("Modalidad", "nombre"), ("Descripción", "descripcion")),
    "cursos": (("Código", "codigo"), ("Nombre", "nombre")),
    "inscripciones": (("Código", "codigo"), ("Aprendiz", "aprendiz.nombre"),
                      ("Curso", "curso.codigo"), ("Estado", "estado")),
}
DECIMALES = {"nota", "promedio", "promedio_general", "nota_maxima", "nota_minima"}
COLORES = {"exito": "32", "advertencia": "33", "error": "31", "titulo": "36"}


def texto_seguro(valor):
    return "".join(caracter if caracter.isprintable() else " " for caracter in str(valor))


def valor_de(registro, ruta):
    valor = registro
    for clave in ruta.split("."):
        if valor is None:
            return None
        if not isinstance(valor, dict) or clave not in valor:
            raise RespuestaInesperada(f"La respuesta de la API no contiene el campo esperado «{ruta}».")
        valor = valor[clave]
    return valor


def mostrar_valor(valor):
    if valor is None:
        return "—"
    if isinstance(valor, (Decimal, float)):
        return f"{valor:.2f}"
    if isinstance(valor, list):
        return ", ".join(map(mostrar_valor, valor)) or "Sin calificaciones"
    return texto_seguro(valor)


def valor_tabla(registro, clave):
    valor = valor_de(registro, clave)
    if clave in DECIMALES and type(valor) in (int, Decimal, float):
        return f"{valor:.2f}"
    if clave == "notas" and isinstance(valor, list):
        return ", ".join(f"{nota:.2f}" if type(nota) in (int, Decimal, float) else mostrar_valor(nota)
                         for nota in valor) or "Sin calificaciones"
    return valor


def registros(datos, *, listado=False):
    if isinstance(datos, dict) and not listado:
        return [datos]
    if isinstance(datos, list) and all(isinstance(item, dict) for item in datos):
        return datos
    raise RespuestaInesperada("La API no devolvió los registros esperados.")


class Terminal:
    def __init__(self, leer=input, escribir=print, color=False, ancho=None):
        self.leer = leer
        self.escribir = escribir
        self.color = color
        self.ancho = ancho or min(120, shutil.get_terminal_size((100, 24)).columns)

    @classmethod
    def interactiva(cls, color):
        return cls(color=color and sys.stdout.isatty())

    def mensaje(self, contenido, nivel=None):
        linea = texto_seguro(contenido)
        if self.color and nivel in COLORES:
            linea = f"\033[{COLORES[nivel]}m{linea}\033[0m"
        self.escribir(linea)

    def encabezado(self, titulo):
        self.escribir("")
        self.mensaje("=" * max(32, len(titulo) + 4), "titulo")
        self.mensaje(f"  {titulo}", "titulo")
        self.mensaje("=" * max(32, len(titulo) + 4), "titulo")

    def tabla(self, cabeceras, filas):
        filas = [tuple(mostrar_valor(valor) for valor in fila) for fila in filas]
        anchos = [max([len(cabecera), *(len(fila[i]) for fila in filas)])
                  for i, cabecera in enumerate(cabeceras)]
        disponible = self.ancho - 3 * (len(cabeceras) - 1)
        while sum(anchos) > disponible:
            i = anchos.index(max(anchos))
            if anchos[i] <= 7:
                break
            anchos[i] -= 1

        def escribir_fila(fila):
            partes = [wrap(celda, width=ancho) or [""] for celda, ancho in zip(fila, anchos)]
            for linea in zip_longest(*partes, fillvalue=""):
                self.escribir(" | ".join(celda.ljust(ancho) for celda, ancho in zip(linea, anchos)).rstrip())

        escribir_fila(cabeceras)
        self.escribir("-+-".join("-" * ancho for ancho in anchos))
        for fila in filas:
            escribir_fila(fila)

    def tabla_registros(self, recurso, datos):
        elementos = registros(datos)
        if not elementos:
            self.mensaje("No hay registros para mostrar.", "advertencia")
            return
        columnas = COLUMNAS[recurso]
        self.tabla(tuple(etiqueta for etiqueta, _ in columnas),
                   [tuple(valor_tabla(registro, clave) for _, clave in columnas) for registro in elementos])

    def selector(self, recurso, elementos):
        columnas = SELECTORES[recurso]
        self.tabla(("Opción", *(etiqueta for etiqueta, _ in columnas)),
                   [(i, *(valor_de(elemento, clave) for _, clave in columnas))
                    for i, elemento in enumerate(elementos, 1)])

    def presentar(self, salida, datos):
        if salida not in COLUMNAS and salida != "grupos" and not isinstance(datos, dict):
            raise RespuestaInesperada("La API no devolvió los datos esperados.")
        if salida in COLUMNAS:
            self.tabla_registros(salida, datos)
        elif salida == "grupos":
            grupos = registros(datos, listado=True)
            if not grupos:
                self.mensaje("El profesor no tiene cursos asignados.", "advertencia")
            for grupo in grupos:
                self.mensaje(f"Curso: {valor_de(grupo, 'curso.codigo')} · {valor_de(grupo, 'curso.nombre')}", "titulo")
                self.tabla_registros("aprendices", valor_de(grupo, "aprendices"))
        elif salida == "resumen":
            self.tabla(("Recurso", "Total"), [(etiqueta, valor_de(datos, clave)) for etiqueta, clave in RESUMEN])
        elif salida == "salud":
            campos = (("Servicio", "servicio"), ("Versión", "version"), ("Estado", "estado"))
            self.tabla(("Campo", "Valor"), [(etiqueta, valor_de(datos, clave)) for etiqueta, clave in campos])
        elif salida == "reporte":
            self.tabla(("Métrica", "Valor"), [(etiqueta, valor_tabla(datos, clave)) for etiqueta, clave in METRICAS])
            self.tabla_registros("calificaciones", valor_de(datos, "calificaciones"))
        else:
            etiqueta = dict((clave, etiqueta) for etiqueta, clave in METRICAS)[salida]
            valor = valor_tabla(datos, salida)
            self.tabla(("Métrica", "Valor"), [(etiqueta, "Sin calificaciones" if valor is None else valor)])

    def error(self, error):
        self.mensaje(str(error), "error")

        def detallar(datos, ruta=""):
            if isinstance(datos, dict):
                for clave, valor in datos.items():
                    detallar(valor, f"{ruta}.{clave}" if ruta else clave)
            elif isinstance(datos, list):
                for valor in datos:
                    detallar(valor, ruta)
            elif datos is not None:
                self.mensaje(f"  {ruta}: {datos}" if ruta else f"  {datos}", "error")

        detallar(getattr(error, "detalles", None))
