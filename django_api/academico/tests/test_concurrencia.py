from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Event
from unittest.mock import patch

from django.db import connection, connections, transaction
from rest_framework.test import APIClient, APITransactionTestCase

from academico.models import Aprendiz, Calificacion, Inscripcion, Modalidad, Persona, Profesor
from academico.services import inscripcion_activa

from .datos import API, APRENDIZ, CURSO, INSCRIPCION, NOTA, PROFESOR, preparar_inscripcion


def post(ruta, datos, iniciar=None):
    try:
        if iniciar is not None:
            iniciar()
        response = APIClient().post(f"{API}/{ruta}", datos, format="json")
        return response.status_code, response.json()
    finally:
        connections.close_all()


class PersistenciaMySQLTests(APITransactionTestCase):
    def setUp(self):
        Modalidad.objects.get_or_create(nombre="titulada")

    def test_persiste_despues_de_cerrar_la_conexion(self):
        preparar_inscripcion(self.client)
        alta = self.client.post(f"{API}/calificaciones", NOTA, format="json")
        self.assertEqual(alta.status_code, 201, alta.content)
        connection.close()
        consulta = APIClient().get(alta["Location"])
        self.assertEqual(consulta.status_code, 200, consulta.content)
        self.assertEqual(consulta.json()["datos"], alta.json()["datos"])

    def test_inscripciones_duplicadas_concurrentes(self):
        for ruta, datos in (("aprendices", APRENDIZ), ("cursos", CURSO)):
            response = self.client.post(f"{API}/{ruta}", datos, format="json")
            self.assertEqual(response.status_code, 201, response.content)

        barrera = Barrier(2, timeout=10)
        with ThreadPoolExecutor(max_workers=2) as executor:
            resultados = [
                executor.submit(post, "inscripciones", INSCRIPCION | {"codigo": codigo}, barrera.wait)
                for codigo in ("INS-A", "INS-B")
            ]
            codigos_http = [resultado.result(timeout=20)[0] for resultado in resultados]
        self.assertCountEqual(codigos_http, [201, 409])
        self.assertEqual(Inscripcion.objects.count(), 1)

    def test_ambos_roles_concurrentes_comparten_una_persona(self):
        datos_personales = {campo: PROFESOR[campo] for campo in ("documento", "nombre", "edad")}
        barrera = Barrier(2, timeout=10)
        with ThreadPoolExecutor(max_workers=2) as executor:
            profesor = executor.submit(post, "profesores", PROFESOR, barrera.wait)
            aprendiz = executor.submit(post, "aprendices", APRENDIZ | datos_personales, barrera.wait)
            for resultado in (profesor, aprendiz):
                codigo_http, datos = resultado.result(timeout=20)
                self.assertEqual(codigo_http, 201, datos)
        self.assertEqual(Persona.objects.count(), 1)
        self.assertEqual(Profesor.objects.get().persona_id, Aprendiz.objects.get().persona_id)

    def test_alta_de_calificacion_espera_al_cierre_de_inscripcion(self):
        preparar_inscripcion(self.client)
        inicio = Event()
        def verificar_inscripcion(inscripcion_id):
            inicio.set()
            return inscripcion_activa(inscripcion_id)

        with (
            patch("academico.serializers.inscripcion_activa", side_effect=verificar_inscripcion),
            ThreadPoolExecutor(max_workers=1) as executor,
        ):
            with transaction.atomic():
                inscripcion = Inscripcion.objects.select_for_update().get(codigo="INS-1")
                inscripcion.estado = Inscripcion.Estado.FINALIZADA
                inscripcion.save(update_fields=["estado"])
                resultado = executor.submit(post, "calificaciones", NOTA)
                self.assertTrue(inicio.wait(timeout=10))
            codigo_http, datos = resultado.result(timeout=20)

        self.assertEqual(codigo_http, 409, datos)
        self.assertFalse(Calificacion.objects.exists())
