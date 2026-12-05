from unittest.mock import patch

from django.core.management.base import CommandError
from django.db import OperationalError, connection
from django.test import TestCase
from rest_framework.test import APITestCase

from academico.models import Calificacion, Inscripcion, Persona
from academico.parsers import MAXIMO_JSON
from config.test_runner import MySQLTestRunner

from .datos import API, APRENDIZ, CURSO, INSCRIPCION, NOTA, PROFESOR, preparar_inscripcion


class ContratoHTTPTests(APITestCase):
    def test_ejecuta_todas_las_operaciones_documentadas(self):
        realizadas = set()

        def ejecutar(metodo, plantilla, estado=200, *, parametros=None, cuerpo=None):
            ruta = f"{API}/{plantilla}"
            response = getattr(self.client, metodo)(ruta.format(**(parametros or {})), cuerpo, format="json")
            self.assertEqual(response.status_code, estado, (metodo, ruta, response.content))
            self.assertTrue(response.json()["exito"])
            self.assertEqual(response["Cache-Control"], "no-store")
            realizadas.add((metodo, ruta))
            if estado == 201:
                self.assertTrue(response["Location"].startswith(f"http://testserver{ruta}/"))
            return response.json()["datos"]

        self.assertEqual(ejecutar("get", "salud")["estado"], "operativo")
        profesor = ejecutar("post", "profesores", 201, cuerpo=PROFESOR)
        aprendiz = ejecutar("post", "aprendices", 201, cuerpo=APRENDIZ)
        modalidad = ejecutar("post", "modalidades", 201, cuerpo={"nombre": "virtual"})
        curso = ejecutar("post", "cursos", 201, cuerpo=CURSO | {"modalidad": modalidad["nombre"]})
        inscripcion = ejecutar("post", "inscripciones", 201, cuerpo=INSCRIPCION)
        for codigo in ("NOTA-1", "NOTA-2", "NOTA-3"):
            ejecutar("post", "calificaciones", 201, cuerpo=NOTA | {"codigo": codigo})

        parametros_profesor = {"documento": profesor["documento"]}
        parametros_aprendiz = {"documento": aprendiz["documento"]}
        parametros_modalidad = {"id": modalidad["id"]}
        parametros_curso = {"codigo": curso["codigo"]}
        parametros_inscripcion = {"codigo": inscripcion["codigo"]}
        parametros_nota = {"codigo": "NOTA-1"}

        for recurso, campo, valor, params in (
            ("profesores", "documento", profesor["documento"], parametros_profesor),
            ("aprendices", "documento", aprendiz["documento"], parametros_aprendiz),
            ("modalidades", "id", modalidad["id"], parametros_modalidad),
            ("cursos", "codigo", curso["codigo"], parametros_curso),
            ("inscripciones", "codigo", inscripcion["codigo"], parametros_inscripcion),
            ("calificaciones", "codigo", "NOTA-1", parametros_nota),
        ):
            with self.subTest(recurso=recurso):
                self.assertIn(valor, [dato[campo] for dato in ejecutar("get", recurso)])
                plantilla = recurso + "/{" + campo + "}"
                self.assertEqual(ejecutar("get", plantilla, parametros=params)[campo], valor)

        cambios = {
            "profesores": (PROFESOR, "especialidad", "Bases de datos", parametros_profesor),
            "aprendices": (APRENDIZ, "direccion", "Calle 20", parametros_aprendiz),
            "cursos": (CURSO | {"modalidad": "virtual"}, "nombre", "Python II", parametros_curso),
        }
        for recurso, (datos, campo, nuevo, params) in cambios.items():
            llave = next(iter(params))
            cuerpo = {k: v for k, v in datos.items() if k != llave} | {campo: nuevo}
            plantilla = recurso + "/{" + llave + "}"
            self.assertEqual(ejecutar("put", plantilla, parametros=params, cuerpo=cuerpo)[campo], nuevo)

        self.assertEqual(ejecutar(
            "put", "modalidades/{id}", parametros=parametros_modalidad,
            cuerpo={"nombre": "híbrida", "descripcion": "En línea y presencial"},
        )["nombre"], "híbrida")
        self.assertEqual(ejecutar(
            "put", "inscripciones/{codigo}", parametros=parametros_inscripcion,
            cuerpo={"fecha_inscripcion": "2025-03-01"},
        )["fecha_inscripcion"], "2025-03-01")
        self.assertEqual(ejecutar(
            "put", "cursos/{codigo}/profesor", parametros=parametros_curso,
            cuerpo={"documento": profesor["documento"]},
        )["profesor"]["documento"], profesor["documento"])
        self.assertEqual(ejecutar(
            "patch", "calificaciones/{codigo}", parametros=parametros_nota, cuerpo={"nota": 4.5},
        )["nota"], 4.5)

        for ruta, parametros, cantidad in (
            ("profesores/{documento}/cursos", parametros_profesor, 1),
            ("profesores/{documento}/aprendices", parametros_profesor, 1),
            ("aprendices/{documento}/cursos", parametros_aprendiz, 1),
            ("aprendices/{documento}/inscripciones", parametros_aprendiz, 1),
            ("aprendices/{documento}/calificaciones", parametros_aprendiz, 3),
            ("aprendices/{documento}/rendimiento", parametros_aprendiz, 1),
            ("cursos/{codigo}/aprendices", parametros_curso, 1),
            ("cursos/{codigo}/inscripciones", parametros_curso, 1),
            ("cursos/{codigo}/calificaciones", parametros_curso, 3),
            ("cursos/{codigo}/rendimiento", parametros_curso, 1),
            ("inscripciones/{codigo}/calificaciones", parametros_inscripcion, 3),
        ):
            with self.subTest(ruta=ruta):
                self.assertEqual(len(ejecutar("get", ruta, parametros=parametros)), cantidad)
        for ruta in ("inscripciones/{codigo}/promedio", "inscripciones/{codigo}/rendimiento"):
            self.assertEqual(ejecutar("get", ruta, parametros=parametros_inscripcion)["promedio"], 3.5)

        self.assertEqual(ejecutar("get", "reportes/resumen"), {
            "profesores": 1, "aprendices": 1, "cursos": 1, "inscripciones": 1, "calificaciones": 3,
        })
        reporte = ejecutar("get", "reportes/calificaciones")
        self.assertEqual(reporte["total_calificaciones"], 3)
        self.assertIn("Promedio general: 3.50", reporte["reporte"])
        self.assertIn("Código: NOTA-1", reporte["reporte"])

        for codigo in ("NOTA-1", "NOTA-2", "NOTA-3"):
            self.assertIsNone(ejecutar("delete", "calificaciones/{codigo}", parametros={"codigo": codigo}))
        for plantilla, params in (
            ("inscripciones/{codigo}", parametros_inscripcion),
            ("cursos/{codigo}", parametros_curso),
            ("modalidades/{id}", parametros_modalidad),
            ("profesores/{documento}", parametros_profesor),
        ):
            self.assertIsNone(ejecutar("delete", plantilla, parametros=params))

        ejecutar("post", "cursos", 201, cuerpo=CURSO)
        ejecutar("post", "inscripciones", 201, cuerpo=INSCRIPCION)
        self.assertEqual(ejecutar(
            "patch", "inscripciones/{codigo}/estado", parametros=parametros_inscripcion,
            cuerpo={"estado": "Finalizada"},
        )["estado"], "Finalizada")
        segundo = ejecutar("post", "aprendices", 201, cuerpo=APRENDIZ | {"documento": "303"})
        self.assertIsNone(ejecutar(
            "delete", "aprendices/{documento}", parametros={"documento": segundo["documento"]},
        ))

        esquema = self.client.get("/api/schema/", HTTP_ACCEPT="application/vnd.oai.openapi+json")
        publicadas = {(metodo, ruta) for ruta, operaciones in esquema.json()["paths"].items()
                      for metodo in operaciones}
        self.assertEqual(len(realizadas), 48)
        self.assertSetEqual(realizadas, publicadas)

    def test_solicitudes_json_invalidas_y_limite(self):
        ruta = f"{API}/profesores"
        for contenido, tipo, codigo in (
            (b"", "application/json", 400),
            (b'{"nombre":"Ana", "nombre":"Luz"}', "application/json", 400),
            (b'{"edad":NaN}', "application/json", 400),
            (b"null", "application/json", 400),
            (b"\xff", "application/json", 400),
            (b"[" * 1200 + b"]" * 1200, "application/json", 400),
            (b'{}' + b" " * (MAXIMO_JSON - 2), "application/json", 422),
            (b'{}' + b" " * (MAXIMO_JSON - 1), "application/json", 413),
            (b"nombre=Ana", "application/x-www-form-urlencoded", 415),
        ):
            with self.subTest(tipo=tipo, longitud=len(contenido), prefijo=contenido[:12]):
                response = self.client.post(ruta, contenido, content_type=tipo)
                self.assertEqual(response.status_code, codigo, response.content)
                self.assertFalse(response.json()["exito"])
                self.assertEqual(response["Cache-Control"], "no-store")
        self.assertFalse(Persona.objects.exists())

    def test_altas_incompletas_no_materializan_registros(self):
        for ruta, campos in (
            ("profesores", {"documento", "nombre", "edad", "codigo", "profesion", "especialidad"}),
            ("aprendices", {"documento", "nombre", "edad", "telefono", "correo", "direccion"}),
            ("modalidades", {"nombre"}),
            ("cursos", {"codigo", "nombre", "descripcion", "duracion_horas", "modalidad"}),
            ("inscripciones", {"codigo", "documento_aprendiz", "codigo_curso"}),
            ("calificaciones", {"codigo", "codigo_inscripcion", "nota"}),
        ):
            with self.subTest(ruta=ruta):
                response = self.client.post(f"{API}/{ruta}", {}, format="json")
                self.assertEqual(response.status_code, 422, response.content)
                self.assertEqual(set(response.json()["errores"]), campos)

        self.assertFalse(Persona.objects.exists())
        self.assertFalse(Inscripcion.objects.exists())
        self.assertFalse(Calificacion.objects.exists())

    def test_precision_conserva_los_digitos_del_json(self):
        preparar_inscripcion(self.client)
        for nota, codigo in (
            ("2.99999999999999999", 422), ("3.000", 201), ("1e-300", 422), ("1e9999999999999999999", 400),
        ):
            with self.subTest(nota=nota):
                cuerpo = f'{{"codigo":"PREC","codigo_inscripcion":"INS-1","nota":{nota}}}'
                response = self.client.post(f"{API}/calificaciones", cuerpo, content_type="application/json")
                self.assertEqual(response.status_code, codigo, response.content)
        self.assertEqual(Calificacion.objects.get().nota, 3)

    def test_distingue_identificadores_invalidos_ausentes_y_metodos(self):
        for ruta, codigo in (
            ("profesores/0005", 422), ("aprendices/-12", 422), ("cursos/MAL.COD", 422),
            ("cursos/NO-EXISTE", 404), ("inscripciones/404/promedio", 404), ("modalidades/998", 404),
        ):
            with self.subTest(ruta=ruta):
                self.assertEqual(self.client.get(f"{API}/{ruta}").status_code, codigo)
        response = self.client.patch(f"{API}/cursos/SIN-REGISTRO", {}, format="json")
        self.assertEqual(response.status_code, 405)
        self.assertIn("PUT", response["Allow"])
        self.assertNotIn("PATCH", response["Allow"])

    def test_fecha_iso_y_telefono_como_texto(self):
        response = self.client.post(f"{API}/aprendices", APRENDIZ | {"telefono": 123456}, format="json")
        self.assertEqual(response.status_code, 422)
        preparar_inscripcion(self.client)
        for fecha in ("20250201", "2025-W05-1", "2025-02-30"):
            with self.subTest(fecha=fecha):
                response = self.client.put(f"{API}/inscripciones/INS-1", {"fecha_inscripcion": fecha},
                                           format="json")
                self.assertEqual(response.status_code, 422, response.content)

    def test_mapea_fallos_operativos_sin_divulgar_detalles(self):
        with patch("academico.views.Profesor.objects.count", side_effect=OperationalError(2006, "privado")):
            response = self.client.get(f"{API}/reportes/resumen")
        self.assertEqual(response.status_code, 503)
        self.assertNotIn("privado", response.content.decode())

        preparar_inscripcion(self.client)
        with patch("academico.views.inscripcion_activa", side_effect=OperationalError(1213, "privado")):
            response = self.client.patch(f"{API}/inscripciones/INS-1/estado",
                                         {"estado": "Finalizada"}, format="json")
        self.assertEqual(response.status_code, 409)
        self.assertNotIn("privado", response.content.decode())
        self.assertEqual(Inscripcion.objects.get().estado, Inscripcion.Estado.ACTIVA)


class ProteccionEsquemaTests(TestCase):
    def test_runner_rechaza_un_esquema_existente(self):
        with patch.object(connection.creation, "create_test_db") as crear:
            with self.assertRaisesMessage(CommandError, "ya existe"):
                MySQLTestRunner().setup_databases()
            crear.assert_not_called()

    def test_runner_rechaza_keepdb(self):
        with self.assertRaisesMessage(CommandError, "sin --keepdb"):
            MySQLTestRunner(keepdb=True).setup_databases()
