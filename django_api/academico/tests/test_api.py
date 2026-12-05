from datetime import date

from django.db import DatabaseError, connection, transaction
from django.utils import timezone
from rest_framework.test import APITestCase

from academico.models import Calificacion, Curso, Inscripcion, Modalidad, Persona, Profesor

from .datos import API, APRENDIZ, CURSO, INSCRIPCION, NOTA, PROFESOR, preparar_inscripcion


class ApiAcademicaTests(APITestCase):
    def solicitar(self, metodo, ruta, codigo_http=200, **datos):
        response = getattr(self.client, metodo)(f"{API}/{ruta}", datos, format="json")
        self.assertEqual(response.status_code, codigo_http, response.content)
        self.assertEqual(response.json()["exito"], codigo_http < 400)
        return response

    def datos(self, metodo, ruta, codigo_http=200, **datos):
        return self.solicitar(metodo, ruta, codigo_http, **datos).json()["datos"]

    def test_salud_listas_y_reportes_vacios(self):
        self.assertEqual(self.datos("get", "salud")["estado"], "operativo")
        self.assertEqual(self.datos("get", "salud/")["estado"], "operativo")
        for recurso in ("profesores", "aprendices", "cursos", "inscripciones", "calificaciones"):
            with self.subTest(recurso=recurso):
                self.assertEqual(self.datos("get", recurso), [])
        self.assertEqual(
            self.datos("get", "reportes/resumen"),
            dict.fromkeys(("profesores", "aprendices", "cursos", "inscripciones", "calificaciones"), 0),
        )
        self.assertEqual(self.datos("get", "reportes/calificaciones"), {
            "total_calificaciones": 0, "promedio_general": None, "nota_minima": None,
            "nota_maxima": None, "calificaciones": [], "reporte": "No hay calificaciones registradas",
        })

    def test_crud_roles_comparten_datos_y_protegen_documento(self):
        documento = PROFESOR["documento"]
        profesor = f"profesores/{documento}"
        aprendiz = f"aprendices/{documento}"
        alta = self.solicitar("post", "profesores", 201, **PROFESOR)
        self.assertTrue(alta["Location"].endswith(f"/{profesor}"))
        self.assertEqual(alta.json()["datos"]["documento"], documento)
        self.solicitar("post", "profesores", 409, **PROFESOR)
        self.solicitar("post", "aprendices", 409, **(APRENDIZ | {"documento": documento}))
        persona = {campo: PROFESOR[campo] for campo in ("documento", "edad", "nombre")}
        self.solicitar("post", "aprendices", 201, **(APRENDIZ | persona))
        self.assertEqual(Persona.objects.count(), 1)

        profesor_editado = {campo: valor for campo, valor in PROFESOR.items() if campo != "documento"}
        self.solicitar("put", profesor, 422, **(profesor_editado | {"documento": "2"}))
        self.solicitar("put", profesor, 200, **(profesor_editado | {"nombre": "Ana María", "edad": 41}))
        self.assertEqual(self.datos("get", aprendiz)["nombre"], "Ana María")

        aprendiz_editado = {campo: valor for campo, valor in APRENDIZ.items() if campo != "documento"}
        self.solicitar("put", aprendiz, 200, **(aprendiz_editado | {"nombre": "Ana Torres"}))
        self.assertEqual(self.datos("get", profesor)["nombre"], "Ana Torres")

        self.solicitar("delete", profesor)
        self.solicitar("get", profesor, 404)
        self.solicitar("get", aprendiz)
        self.assertEqual(Persona.objects.count(), 1)
        self.solicitar("delete", aprendiz)
        self.assertFalse(Persona.objects.exists())

    def test_codigo_profesional_unico_y_rollback(self):
        self.solicitar("post", "profesores", 201, **PROFESOR)
        segundo = PROFESOR | {"documento": 222}
        self.solicitar("post", "profesores", 409, **segundo)
        self.assertFalse(Persona.objects.filter(documento="222").exists())
        self.solicitar("post", "profesores", 201, **(segundo | {"codigo": 43}))
        cambios = {campo: valor for campo, valor in segundo.items() if campo != "documento"}
        self.solicitar("put", "profesores/222", 409, **(cambios | {"nombre": "Nombre temporal"}))
        self.assertEqual(self.datos("get", "profesores/222")["nombre"], PROFESOR["nombre"])
        self.assertEqual(Profesor.objects.count(), 2)

    def test_modalidades_catalogo_y_crud_curso(self):
        self.assertEqual(
            {item["nombre"] for item in self.datos("get", "modalidades")},
            {"titulada", "complementaria"},
        )
        nueva = self.datos("post", "modalidades", 201, nombre="virtual")
        ruta = f"modalidades/{nueva['id']}"
        self.solicitar("post", "modalidades", 409, nombre="VIRTUAL")
        self.assertEqual(self.datos("get", ruta)["nombre"], "virtual")
        self.solicitar("put", ruta, nombre="a distancia", descripcion="Clases virtuales")
        curso = self.datos("post", "cursos", 201, **CURSO)
        self.assertIsNone(curso["profesor"])
        self.solicitar("post", "cursos", 409, **CURSO)
        self.solicitar("post", "cursos", 201, **(CURSO | {"codigo": "py-1"}))
        self.solicitar("post", "cursos", 422, **(CURSO | {"codigo": "OTRO", "modalidad": "inexistente"}))
        cambios = {campo: valor for campo, valor in CURSO.items() if campo != "codigo"}
        self.solicitar("put", "cursos/PY-1", 422, **(cambios | {"codigo": "OTRO"}))
        self.solicitar("put", "cursos/PY-1", 200, **(cambios | {"modalidad": "A DISTANCIA"}))
        self.assertEqual(self.datos("get", "cursos/PY-1")["modalidad"], "a distancia")
        self.solicitar("delete", ruta, 409)
        self.solicitar("delete", "cursos/PY-1")
        self.solicitar("get", "cursos/PY-1", 404)
        self.solicitar("get", "cursos/py-1")
        self.solicitar("delete", ruta)
        self.solicitar("get", ruta, 404)

    def test_asignacion_reemplazo_consultas_y_dependencias(self):
        preparar_inscripcion(self.client)
        documento = PROFESOR["documento"]
        curso = "cursos/PY-1"
        self.solicitar("put", f"{curso}/profesor", 404, documento=documento)
        self.solicitar("post", "profesores", 201, **PROFESOR)
        self.solicitar("put", f"{curso}/profesor", 200, documento=documento)
        self.solicitar("delete", f"profesores/{documento}", 409)
        self.solicitar("post", "profesores", 201, **(PROFESOR | {"documento": 222, "codigo": 43}))
        asignado = self.datos("put", f"{curso}/profesor", 200, documento=222)
        self.assertEqual(asignado["profesor"]["documento"], "222")
        self.assertEqual(self.datos("get", f"profesores/{documento}/cursos"), [])
        self.solicitar("delete", f"profesores/{documento}")
        self.assertEqual(self.datos("get", "profesores/222/cursos")[0]["codigo"], "PY-1")
        grupo = self.datos("get", "profesores/222/aprendices")[0]
        self.assertEqual(grupo["curso"]["codigo"], "PY-1")
        self.assertEqual(grupo["aprendices"][0]["documento"], "1001")
        self.assertEqual(self.datos("get", f"{curso}/aprendices")[0]["documento"], "1001")
        self.assertEqual(self.datos("get", "aprendices/1001/cursos")[0]["codigo"], "PY-1")
        for ruta in (curso, "aprendices/1001"):
            self.assertEqual(self.datos("get", f"{ruta}/inscripciones")[0]["codigo"], "INS-1")
            self.solicitar("delete", ruta, 409)

    def test_crud_inscripcion_y_transiciones(self):
        self.solicitar("post", "inscripciones", 404, **INSCRIPCION)
        preparar_inscripcion(self.client)
        ruta = "inscripciones/INS-1"
        alta = self.datos("get", ruta)
        self.assertEqual(alta["estado"], "Activa")
        self.assertEqual(alta["fecha_inscripcion"], timezone.localdate().isoformat())
        self.solicitar("post", "inscripciones", 409, **(INSCRIPCION | {"codigo": "DUP"}))
        self.solicitar("patch", f"{ruta}/estado", 422, estado="Activa")
        self.solicitar("put", ruta, 422, fecha_inscripcion="0999-12-31")
        editada = self.datos("put", ruta, 200, fecha_inscripcion="2025-01-02")
        self.assertEqual(editada["fecha_inscripcion"], "2025-01-02")
        self.solicitar("put", ruta, 422, fecha_inscripcion="2025-01-02", codigo_curso="OTRO")
        self.solicitar("patch", f"{ruta}/estado", 200, estado="Cancelada")
        self.solicitar("patch", f"{ruta}/estado", 409, estado="Finalizada")
        self.solicitar("put", ruta, 409, fecha_inscripcion="2025-02-25")
        self.solicitar("delete", ruta, 409)
        self.solicitar("post", "inscripciones", 409, **(INSCRIPCION | {"codigo": "OTRA"}))
        self.assertEqual(Inscripcion.objects.get().fecha_inscripcion, date(2025, 1, 2))

    def test_eliminar_inscripcion_activa_sin_calificaciones(self):
        preparar_inscripcion(self.client)
        self.solicitar("delete", "inscripciones/INS-1")
        self.solicitar("get", "inscripciones/INS-1", 404)
        self.solicitar("post", "inscripciones", 201, **INSCRIPCION)

    def test_calificaciones_rendimiento_y_reportes(self):
        preparar_inscripcion(self.client)
        inscripcion = "inscripciones/INS-1"
        self.assertEqual(self.datos("get", f"{inscripcion}/rendimiento")["estado"], "Pendiente")
        self.solicitar("get", f"{inscripcion}/promedio", 422)
        self.solicitar("post", "calificaciones", 404, **(NOTA | {"codigo_inscripcion": "OTRA"}))
        primera = self.datos("post", "calificaciones", 201, **(NOTA | {"nota": 2.99}))
        self.assertEqual(primera["fecha"], timezone.localdate().isoformat())
        self.solicitar("post", "calificaciones", 409, **NOTA)
        self.solicitar("post", "calificaciones", 201, **(NOTA | {"codigo": "NOTA-2", "fecha": "2025-03-04"}))
        self.solicitar("get", f"{inscripcion}/promedio", 422)
        self.solicitar("post", "calificaciones", 201, **(NOTA | {"codigo": "NOTA-3"}))
        self.assertEqual(self.datos("get", f"{inscripcion}/promedio")["promedio"], 3)
        self.assertEqual(self.datos("get", f"{inscripcion}/promedio")["estado"], "Aprobado")
        for ruta in (inscripcion, "aprendices/1001", "cursos/PY-1"):
            self.assertEqual(len(self.datos("get", f"{ruta}/calificaciones")), 3)
        for ruta in ("aprendices/1001", "cursos/PY-1"):
            self.assertEqual(self.datos("get", f"{ruta}/rendimiento")[0]["notas"], [2.99, 3, 3])
        self.solicitar("delete", inscripcion, 409)
        nota = self.datos("patch", "calificaciones/NOTA-2", 200, nota=0)
        self.assertEqual(nota["fecha"], "2025-03-04")
        self.assertEqual(self.datos("get", f"{inscripcion}/promedio")["estado"], "Reprobado")
        self.solicitar("patch", "calificaciones/NOTA-2", 422, nota=3, fecha="2025-02-02")
        self.solicitar("patch", "calificaciones/NOTA-2", 422)
        reporte = self.datos("get", "reportes/calificaciones")
        self.assertEqual(
            [reporte[k] for k in ("total_calificaciones", "promedio_general", "nota_minima", "nota_maxima")],
            [3, 2, 0, 3],
        )
        self.assertEqual(len(reporte["calificaciones"]), 3)
        self.assertEqual(self.datos("get", "reportes/resumen")["calificaciones"], 3)
        self.solicitar("delete", "calificaciones/NOTA-3")
        self.assertEqual(self.datos("get", f"{inscripcion}/rendimiento")["estado"], "Pendiente")
        self.solicitar("patch", f"{inscripcion}/estado", 200, estado="Finalizada")
        self.solicitar("patch", f"{inscripcion}/estado", 409, estado="Cancelada")
        self.solicitar("post", "calificaciones", 409, **(NOTA | {"codigo": "NUEVA"}))
        self.solicitar("patch", "calificaciones/NOTA-2", 409, nota=5)
        self.solicitar("delete", "calificaciones/NOTA-2", 409)
        self.assertEqual(self.datos("get", "calificaciones/NOTA-2")["nota"], 0)

    def test_solicitudes_invalidas_y_errores_http(self):
        ejemplos = (
            ("profesores", PROFESOR, {"documento": "001"}),
            ("profesores", PROFESOR, {"documento": 10**20}),
            ("profesores", PROFESOR, {"documento": True}),
            ("profesores", PROFESOR, {"edad": -1}),
            ("profesores", PROFESOR, {"edad": True}),
            ("profesores", PROFESOR, {"codigo": 0}),
            ("profesores", PROFESOR, {"profesion": "  "}),
            ("aprendices", APRENDIZ, {"correo": "invalido"}),
            ("aprendices", APRENDIZ, {"telefono": "numero"}),
            ("aprendices", APRENDIZ, {"direccion": 12}),
            ("cursos", CURSO, {"duracion_horas": 0}),
            ("cursos", CURSO, {"duracion_horas": 2**32}),
            ("cursos", CURSO, {"codigo": "A B"}),
        )
        for ruta, datos, cambio in ejemplos:
            with self.subTest(ruta=ruta, cambio=cambio):
                response = self.solicitar("post", ruta, 422, **(datos | cambio))
                self.assertIn(next(iter(cambio)), response.json()["errores"])
        preparar_inscripcion(self.client)
        for nota in (-0.01, 5.01, 3.005, True, "4.50"):
            with self.subTest(nota=nota):
                self.solicitar("post", "calificaciones", 422, **(NOTA | {"nota": nota}))
        self.solicitar("post", "calificaciones", 201, **(NOTA | {"nota": 5}))
        self.solicitar("get", "ruta-inexistente", 404)
        self.solicitar("put", "calificaciones/NOTA-1", 405, nota=4)
        self.assertEqual(self.client.post(f"{API}/cursos", "{", content_type="application/json").status_code, 400)
        self.assertEqual(self.client.post(f"{API}/cursos", [], format="json").status_code, 400)

    def test_restricciones_mysql_activas_sin_pasar_por_api(self):
        preparar_inscripcion(self.client)
        curso = Curso.objects.get()
        modalidad = Modalidad.objects.get(nombre="titulada")
        inscripcion = Inscripcion.objects.get()
        intentos = [
            lambda: Persona.objects.create(documento="0", nombre="Válida", edad=1),
            lambda: Persona.objects.create(documento="700", nombre=" \t ", edad=1),
            lambda: Curso.objects.filter(pk=curso.pk).update(duracion_horas=0),
            lambda: Curso.objects.create(codigo="A B", nombre="Curso", descripcion="Texto",
                                         duracion_horas=1, modalidad=modalidad),
            lambda: Inscripcion.objects.filter(pk=inscripcion.pk).update(estado="activa"),
            lambda: Calificacion.objects.create(codigo="INVALIDA", inscripcion=inscripcion, nota=5.01),
        ]
        for intento in intentos:
            with self.assertRaises(DatabaseError), transaction.atomic():
                intento()

    def test_backend_mysql_y_esquema_independiente(self):
        self.assertEqual(connection.vendor, "mysql")
        with connection.cursor() as cursor:
            cursor.execute("SELECT DATABASE(), VERSION(), @@transaction_isolation")
            base, version, aislamiento = cursor.fetchone()
        self.assertEqual(base, connection.settings_dict["TEST"]["NAME"])
        self.assertTrue(base.endswith("_test"))
        self.assertTrue(version.startswith("8.4."))
        self.assertEqual(aislamiento, "READ-COMMITTED")

    def test_openapi_y_swagger(self):
        esquema = self.client.get("/api/schema/", HTTP_ACCEPT="application/vnd.oai.openapi+json")
        self.assertEqual(esquema.status_code, 200)
        rutas = esquema.json()["paths"]
        self.assertIn("patch", rutas[f"{API}/inscripciones/{{codigo}}/estado"])
        self.assertIn("409", rutas[f"{API}/cursos/{{codigo}}"]["delete"]["responses"])
        self.assertIn("200", rutas[f"{API}/cursos/{{codigo}}"]["delete"]["responses"])
        self.assertIn("swagger-ui", self.client.get("/api/docs/").content.decode())
