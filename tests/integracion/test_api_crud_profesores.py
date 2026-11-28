from threading import Thread

from tests.integracion.test_api_mysql import (
    BaseIntegracionAPI
)

from persistencia.fabrica import crear_sistema_mysql

from api.rutas import crear_enrutador
from api.servidor import crear_servidor


class TestAPICRUDProfesores(BaseIntegracionAPI):

    def setUp(self):

        super().setUp()

        self.ruta_profesor = (
            f"/profesores/{self.doc_profesor}"
        )

        self.actualizacion = {
            "nombre": "Profesor actualizado",
            "edad": 40,
            "profesion": "Ingeniero de sistemas",
            "codigo": self.codigo_profesor + 1,
            "especialidad": "Bases de datos"
        }

    def actualizar_profesor_api(self):

        respuesta = self.solicitar_http(
            "PUT",
            self.ruta_profesor,
            self.actualizacion
        )

        return self.verificar_http(
            respuesta,
            200
        )

    def consultar_profesor_api(self):

        respuesta = self.solicitar_http(
            "GET",
            self.ruta_profesor
        )

        return self.verificar_http(
            respuesta,
            200
        )

    def eliminar_profesor_api(self):

        respuesta = self.solicitar_http(
            "DELETE",
            self.ruta_profesor
        )

        return self.verificar_http(
            respuesta,
            200
        )

    def limpiar_segundo_profesor(self):

        self.sistema.eliminar_profesor(
            self.doc_aprendiz
        )

    def limpiar_aprendiz_compartido(self):

        with self.conexion.transaccion() as cn:

            cursor = cn.cursor()

            try:

                cursor.execute("""
                    DELETE a
                    FROM aprendiz a
                    INNER JOIN persona p
                        ON p.id_persona = a.id_persona
                    WHERE p.documento = %s
                """, (str(self.doc_profesor),))

                cursor.execute("""
                    DELETE p
                    FROM persona p
                    LEFT JOIN profesor pr
                        ON pr.id_persona = p.id_persona
                    WHERE p.documento = %s
                      AND pr.id_persona IS NULL
                """, (str(self.doc_profesor),))

            finally:

                cursor.close()

    def reiniciar_servidor(self):

        self.detener_servidor()

        self.sistema = crear_sistema_mysql(
            pruebas=True
        )

        self.enrutador = crear_enrutador(
            self.sistema
        )

        self.servidor = crear_servidor(
            self.enrutador,
            puerto=0
        )

        self.hilo = Thread(
            target=self.servidor.serve_forever,
            kwargs={"poll_interval": 0.01},
            daemon=True
        )

        self.hilo.start()

        puerto = self.servidor.server_address[1]

        self.url_base = (
            f"http://127.0.0.1:{puerto}/api/v1"
        )

    # Pruebas de actualizacion

    def test_actualizar_profesor_mysql(self):

        self.registrar_profesor_api()

        datos = self.actualizar_profesor_api()

        esperado = {
            **self.actualizacion,
            "documento": self.doc_profesor
        }

        self.assertEqual(datos, esperado)

    def test_consultar_profesor_actualizado_mysql(self):

        self.registrar_profesor_api()

        actualizado = self.actualizar_profesor_api()

        consultado = self.consultar_profesor_api()

        self.assertEqual(
            consultado,
            actualizado
        )

    def test_actualizar_profesor_inexistente_mysql(self):

        respuesta = self.solicitar_http(
            "PUT",
            self.ruta_profesor,
            self.actualizacion
        )

        self.verificar_http(
            respuesta,
            404,
            False
        )

    def test_actualizar_codigo_duplicado_mysql(self):

        anterior = self.registrar_profesor_api()

        segundo = {
            **self.datos_profesor,
            "documento": self.doc_aprendiz,
            "nombre": "Segundo profesor",
            "codigo": self.actualizacion["codigo"]
        }

        respuesta = self.solicitar_http(
            "POST",
            "/profesores",
            segundo
        )

        if respuesta[0] == 201:

            self.addCleanup(
                self.limpiar_segundo_profesor
            )

        self.verificar_http(respuesta, 201)

        respuesta = self.solicitar_http(
            "PUT",
            self.ruta_profesor,
            self.actualizacion
        )

        self.verificar_http(
            respuesta,
            409,
            False
        )

        actual = self.consultar_profesor_api()

        self.assertEqual(
            actual,
            anterior
        )

    def test_actualizar_datos_invalidos_mysql(self):

        anterior = self.registrar_profesor_api()

        valores = (
            ("nombre", ""),
            ("edad", -1),
            ("edad", True),
            ("profesion", ""),
            ("codigo", 0),
            ("codigo", True),
            ("especialidad", "")
        )

        for campo, valor in valores:

            with self.subTest(
                campo=campo,
                valor=valor
            ):

                datos = {
                    **self.actualizacion,
                    campo: valor
                }

                respuesta = self.solicitar_http(
                    "PUT",
                    self.ruta_profesor,
                    datos
                )

                self.verificar_http(
                    respuesta,
                    422,
                    False
                )

        actual = self.consultar_profesor_api()

        self.assertEqual(
            actual,
            anterior
        )

    def test_actualizar_documento_invalido_mysql(self):

        respuesta = self.solicitar_http(
            "PUT",
            "/profesores/ABC",
            self.actualizacion
        )

        self.verificar_http(
            respuesta,
            422,
            False
        )

    def test_actualizar_documento_no_permitido_mysql(self):

        anterior = self.registrar_profesor_api()

        datos = {
            **self.actualizacion,
            "documento": self.doc_aprendiz
        }

        respuesta = self.solicitar_http(
            "PUT",
            self.ruta_profesor,
            datos
        )

        self.verificar_http(
            respuesta,
            422,
            False
        )

        actual = self.consultar_profesor_api()

        self.assertEqual(
            actual,
            anterior
        )

    def test_actualizar_sin_cambios_mysql(self):

        anterior = self.registrar_profesor_api()

        datos = self.datos_profesor.copy()

        del datos["documento"]

        respuesta = self.solicitar_http(
            "PUT",
            self.ruta_profesor,
            datos
        )

        actual = self.verificar_http(
            respuesta,
            200
        )

        self.assertEqual(
            actual,
            anterior
        )

    def test_actualizar_conserva_curso_mysql(self):

        self.registrar_profesor_api()

        self.registrar_curso_api()

        self.asignar_profesor_api()

        actualizado = self.actualizar_profesor_api()

        respuesta = self.solicitar_http(
            "GET",
            f"/cursos/{self.codigo_curso}"
        )

        curso = self.verificar_http(
            respuesta,
            200
        )

        self.assertEqual(
            curso["profesor"],
            actualizado
        )

        self.assertEqual(
            curso["profesor"]["documento"],
            self.doc_profesor
        )

    # Pruebas de eliminacion

    def test_eliminar_profesor_mysql(self):

        self.registrar_profesor_api()

        datos = self.eliminar_profesor_api()

        self.assertEqual(
            datos,
            {"documento": self.doc_profesor}
        )

        self.assertIsNone(
            self.sistema.buscar_profesor(
                self.doc_profesor
            )
        )

    def test_consultar_profesor_eliminado_mysql(self):

        self.registrar_profesor_api()

        self.eliminar_profesor_api()

        respuesta = self.solicitar_http(
            "GET",
            self.ruta_profesor
        )

        self.verificar_http(
            respuesta,
            404,
            False
        )

    def test_eliminar_profesor_inexistente_mysql(self):

        respuesta = self.solicitar_http(
            "DELETE",
            self.ruta_profesor
        )

        self.verificar_http(
            respuesta,
            404,
            False
        )

    def test_eliminar_profesor_con_curso_mysql(self):

        anterior = self.registrar_profesor_api()

        self.registrar_curso_api()

        self.asignar_profesor_api()

        respuesta = self.solicitar_http(
            "DELETE",
            self.ruta_profesor
        )

        self.verificar_http(
            respuesta,
            409,
            False
        )

        actual = self.consultar_profesor_api()

        self.assertEqual(
            actual,
            anterior
        )

        respuesta = self.solicitar_http(
            "GET",
            f"/cursos/{self.codigo_curso}"
        )

        curso = self.verificar_http(
            respuesta,
            200
        )

        self.assertEqual(
            curso["profesor"]["documento"],
            self.doc_profesor
        )

    def test_eliminar_conserva_rol_aprendiz_mysql(self):

        self.registrar_profesor_api()

        aprendiz = {
            **self.datos_aprendiz,
            "documento": self.doc_profesor,
            "nombre": self.profesor.nombre,
            "edad": self.profesor.edad
        }

        respuesta = self.solicitar_http(
            "POST",
            "/aprendices",
            aprendiz
        )

        if respuesta[0] == 201:

            self.addCleanup(
                self.limpiar_aprendiz_compartido
            )

        anterior = self.verificar_http(
            respuesta,
            201
        )

        self.eliminar_profesor_api()

        respuesta = self.solicitar_http(
            "GET",
            self.ruta_profesor
        )

        self.verificar_http(
            respuesta,
            404,
            False
        )

        respuesta = self.solicitar_http(
            "GET",
            f"/aprendices/{self.doc_profesor}"
        )

        actual = self.verificar_http(
            respuesta,
            200
        )

        self.assertEqual(
            actual,
            anterior
        )

    # Prueba de persistencia

    def test_actualizacion_profesor_persistente_mysql(self):

        self.registrar_profesor_api()

        anterior = self.actualizar_profesor_api()

        self.reiniciar_servidor()

        actual = self.consultar_profesor_api()

        self.assertEqual(
            actual,
            anterior
        )

        self.assertEqual(
            actual,
            {
                **self.actualizacion,
                "documento": self.doc_profesor
            }
        )
