from decimal import Decimal

from django.db import connection
from django.test.utils import CaptureQueriesContext
from rest_framework.test import APITestCase

from academico.models import Aprendiz, Calificacion, Curso, Inscripcion, Modalidad, Persona, Profesor

from .datos import API


class ConsultasMySQLTests(APITestCase):
    def test_consultas_constantes_al_crecer_el_volumen(self):
        modalidad = Modalidad.objects.get(nombre="titulada")
        profesor = Profesor.objects.create(
            persona=Persona.objects.create(documento="111", nombre="Docente", edad=40),
            codigo=42, profesion="Ingeniería", especialidad="Python",
        )
        curso_base = self.crear_curso("BASE", profesor, modalidad)
        aprendiz_base = self.crear_aprendiz("222")
        inscripcion_base = Inscripcion.objects.create(
            codigo="BASE", curso=curso_base, aprendiz=aprendiz_base,
        )
        rutas = {
            "profesores": 1,
            "aprendices": 1,
            "cursos": 1,
            "inscripciones": 1,
            "calificaciones": 1,
            "profesores/111/aprendices": 3,
            "aprendices/222/inscripciones": 2,
            "cursos/BASE/calificaciones": 2,
            "aprendices/222/rendimiento": 3,
            "cursos/BASE/rendimiento": 3,
            "inscripciones/BASE/rendimiento": 2,
            "inscripciones/BASE/promedio": 2,
            "reportes/resumen": 5,
            "reportes/calificaciones": 1,
        }
        for inicio, total in ((0, 1), (1, 25)):
            for indice in range(inicio, total):
                curso = self.crear_curso(f"C-{indice}", profesor, modalidad)
                aprendiz = self.crear_aprendiz(str(1000 + indice))
                inscripcion_curso = Inscripcion.objects.create(
                    codigo=f"IC-{indice}", curso=curso_base, aprendiz=aprendiz,
                )
                inscripcion_aprendiz = Inscripcion.objects.create(
                    codigo=f"IA-{indice}", curso=curso, aprendiz=aprendiz_base,
                )
                Calificacion.objects.bulk_create([
                    Calificacion(codigo=f"{inscripcion.codigo}-{indice}-{nota}",
                                 inscripcion=inscripcion, nota=Decimal("3.00"))
                    for inscripcion in (inscripcion_curso, inscripcion_aprendiz, inscripcion_base)
                    for nota in range(4)
                ])
            for ruta, consultas in rutas.items():
                with self.subTest(volumen=total, ruta=ruta):
                    filas = []

                    def medir(execute, sql, params, many, context):
                        resultado = execute(sql, params, many, context)
                        filas.append(context["cursor"].rowcount)
                        return resultado

                    with connection.execute_wrapper(medir), CaptureQueriesContext(connection) as registro:
                        respuesta = self.client.get(f"{API}/{ruta}")
                    self.assertEqual(respuesta.status_code, 200, respuesta.content)
                    self.assertEqual(len(registro), consultas, registro.captured_queries)
                    if ruta.endswith("/promedio"):
                        self.assertEqual(respuesta.json()["datos"]["promedio"], 3)
                        self.assertEqual(filas[-1], 1)
                        self.assertIn("SUM(", registro.captured_queries[-1]["sql"])
                        print(f"Medición promedio, {total * 4} notas: {filas[-1]} fila de la agregación")

    @staticmethod
    def crear_curso(codigo, profesor, modalidad):
        return Curso.objects.create(
            codigo=codigo, nombre=codigo, descripcion="Curso de medición", duracion_horas=40,
            profesor=profesor, modalidad=modalidad,
        )

    @staticmethod
    def crear_aprendiz(documento):
        persona = Persona.objects.create(documento=documento, nombre=f"Aprendiz {documento}", edad=25)
        return Aprendiz.objects.create(
            persona=persona, telefono="12345", correo="correo@example.com", direccion="Calle 1",
        )
