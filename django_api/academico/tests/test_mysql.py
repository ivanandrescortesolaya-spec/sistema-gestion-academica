from decimal import Decimal

from django.db import IntegrityError, connection, transaction
from django.test import TestCase

from academico.models import Aprendiz, Calificacion, Curso, Inscripcion, Modalidad, Persona, Profesor


class RestriccionesMySQLTests(TestCase):
    def test_esquema_con_claves_indices_y_precision(self):
        modelos = (Persona, Profesor, Aprendiz, Modalidad, Curso, Inscripcion, Calificacion)
        tablas = {modelo._meta.db_table for modelo in modelos}
        relaciones = {
            ("academico_profesor", "persona_id", "academico_persona"),
            ("academico_aprendiz", "persona_id", "academico_persona"),
            ("academico_curso", "modalidad_id", "academico_modalidad"),
            ("academico_curso", "profesor_id", "academico_profesor"),
            ("academico_inscripcion", "curso_id", "academico_curso"),
            ("academico_inscripcion", "aprendiz_id", "academico_aprendiz"),
            ("academico_calificacion", "inscripcion_id", "academico_inscripcion"),
        }
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT TABLE_NAME, ENGINE, TABLE_COLLATION FROM information_schema.TABLES "
                "WHERE TABLE_SCHEMA = DATABASE()"
            )
            academicas = {tabla: (motor, colacion) for tabla, motor, colacion in cursor if tabla in tablas}
            self.assertEqual(academicas, dict.fromkeys(tablas, ("InnoDB", "utf8mb4_0900_ai_ci")))
            cursor.execute(
                "SELECT NUMERIC_PRECISION, NUMERIC_SCALE FROM information_schema.COLUMNS "
                "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = %s AND COLUMN_NAME = %s",
                ["academico_calificacion", "nota"],
            )
            self.assertEqual(cursor.fetchone(), (3, 2))
            metadatos = {
                tabla: connection.introspection.get_constraints(cursor, tabla) for tabla in tablas
            }

        referenciadas = set()
        for tabla, restricciones in metadatos.items():
            with self.subTest(tabla=tabla):
                claves = [info for info in restricciones.values() if info["primary_key"]]
                self.assertEqual(len(claves), 1)
                self.assertTrue(any(info["check"] for info in restricciones.values()))
                for info in restricciones.values():
                    if info["foreign_key"]:
                        columna = info["columns"][0]
                        referenciadas.add((tabla, columna, info["foreign_key"][0]))
                        self.assertTrue(any(
                            indice["columns"][0] == columna
                            for indice in restricciones.values()
                            if indice["index"] or indice["primary_key"] or indice["unique"]
                        ))
        self.assertSetEqual(referenciadas, relaciones)
        self.assertTrue(metadatos["academico_inscripcion"]["inscripcion_aprendiz_curso"]["unique"])

    def test_mysql_conserva_codigos_sensibles_a_mayusculas_y_validacion_decimal(self):
        modalidad = Modalidad.objects.get(nombre="titulada")
        persona = Persona.objects.create(documento="123", nombre="María", edad=99)
        aprendiz = Aprendiz.objects.create(
            persona=persona, telefono="+57", correo="m@example.com", direccion="Calle 2",
        )
        for codigo in ("Mis-Notas", "mis-notas"):
            curso = Curso.objects.create(
                codigo=codigo, modalidad=modalidad, nombre="Curso", descripcion="Texto", duracion_horas=1,
            )
            inscripcion = Inscripcion.objects.create(codigo=codigo, curso=curso, aprendiz=aprendiz)
            Calificacion.objects.create(codigo=codigo, inscripcion=inscripcion, nota=Decimal("4.01"))
        self.assertCountEqual(Calificacion.objects.values_list("codigo", flat=True), ["Mis-Notas", "mis-notas"])
        self.assertEqual(Calificacion.objects.get(codigo="Mis-Notas").nota, Decimal("4.01"))
        with self.assertRaises(IntegrityError), transaction.atomic():
            Inscripcion.objects.create(codigo="NUEVA", curso=curso, aprendiz=aprendiz)
        with self.assertRaises(IntegrityError), transaction.atomic(), connection.cursor() as cursor:
            cursor.execute("DELETE FROM academico_curso WHERE id = %s", [curso.pk])
        self.assertTrue(Curso.objects.filter(pk=curso.pk).exists())
