
import unittest

from tests.api_rest import BasePruebasAPI

from api.excepciones import (
    DatosInvalidos,
    Conflicto,
    RecursoNoEncontrado
)


class TestCRUDProfesoresAPI(BasePruebasAPI):

    def setUp(self):

        super().setUp()

        self.profesor = {
            "nombre": "Profesor Prueba",
            "documento": 123456789,
            "edad": 35,
            "profesion": "Ingeniero",
            "codigo": 1001,
            "especialidad": "Python"
        }

        self.actualizacion = {
            "nombre": "Profesor Actualizado",
            "edad": 40,
            "profesion": "Ingeniero de sistemas",
            "codigo": 1002,
            "especialidad": "Bases de datos"
        }

        self.ruta = "/profesores/123456789"

    def registrar_profesor(self):

        respuesta = self.solicitar(
            "POST", "/profesores", self.profesor
        )

        self.verificar_respuesta(respuesta, 201)

    def preparar_curso(self):

        respuesta = self.solicitar(
            "POST",
            "/cursos",
            {
                "codigo": "CUR-001",
                "nombre": "Python",
                "descripcion": "Curso de prueba",
                "duracion_horas": 48,
                "modalidad": "complementaria"
            }
        )

        self.verificar_respuesta(respuesta, 201)

        respuesta = self.solicitar(
            "PUT",
            "/cursos/CUR-001/profesor",
            {"documento": 123456789}
        )

        self.verificar_respuesta(respuesta, 200)

    # Actualizacion

    def test_actualizar_profesor(self):

        self.registrar_profesor()

        respuesta = self.solicitar(
            "PUT", self.ruta, self.actualizacion
        )

        self.verificar_respuesta(respuesta, 200)

        self.assertEqual(
            respuesta.contenido["datos"],
            {
                **self.actualizacion,
                "documento": 123456789
            }
        )

    def test_consultar_profesor_actualizado(self):

        self.registrar_profesor()

        self.solicitar(
            "PUT", self.ruta, self.actualizacion
        )

        respuesta = self.solicitar("GET", self.ruta)

        self.verificar_respuesta(respuesta, 200)

        self.assertEqual(
            respuesta.contenido["datos"],
            {
                **self.actualizacion,
                "documento": 123456789
            }
        )

    def test_actualizar_profesor_inexistente(self):

        with self.assertRaises(RecursoNoEncontrado):

            self.solicitar(
                "PUT", self.ruta, self.actualizacion
            )

    def test_actualizar_documento_invalido(self):

        with self.assertRaises(DatosInvalidos):

            self.solicitar(
                "PUT",
                "/profesores/ABC",
                self.actualizacion
            )

    def test_actualizar_campos_faltantes(self):

        self.registrar_profesor()

        for campo in self.actualizacion:

            with self.subTest(campo=campo):

                datos = self.actualizacion.copy()

                del datos[campo]

                with self.assertRaises(DatosInvalidos):

                    self.solicitar(
                        "PUT", self.ruta, datos
                    )

    def test_actualizar_campos_desconocidos(self):

        self.registrar_profesor()

        datos = {
            **self.actualizacion,
            "campo_extra": True
        }

        with self.assertRaises(DatosInvalidos):

            self.solicitar("PUT", self.ruta, datos)

    def test_actualizar_documento_no_permitido(self):

        self.registrar_profesor()

        datos = {
            **self.actualizacion,
            "documento": 999999999
        }

        with self.assertRaises(DatosInvalidos):

            self.solicitar("PUT", self.ruta, datos)

        respuesta = self.solicitar("GET", self.ruta)

        self.assertEqual(
            respuesta.contenido["datos"],
            self.profesor
        )

    def test_actualizar_datos_invalidos(self):

        self.registrar_profesor()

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

            with self.subTest(campo=campo):

                datos = {
                    **self.actualizacion,
                    campo: valor
                }

                with self.assertRaises(DatosInvalidos):

                    self.solicitar(
                        "PUT", self.ruta, datos
                    )

    def test_actualizar_codigo_duplicado(self):

        self.registrar_profesor()

        respuesta = self.solicitar(
            "POST",
            "/profesores",
            {
                **self.profesor,
                "documento": 987654321,
                "codigo": 1002
            }
        )

        self.verificar_respuesta(respuesta, 201)

        with self.assertRaises(Conflicto):

            self.solicitar(
                "PUT", self.ruta, self.actualizacion
            )

        respuesta = self.solicitar("GET", self.ruta)

        self.assertEqual(
            respuesta.contenido["datos"],
            self.profesor
        )

    def test_actualizar_sin_cambios(self):

        self.registrar_profesor()

        datos = self.profesor.copy()

        del datos["documento"]

        respuesta = self.solicitar(
            "PUT", self.ruta, datos
        )

        self.verificar_respuesta(respuesta, 200)

        self.assertEqual(
            respuesta.contenido["datos"],
            self.profesor
        )

    def test_actualizar_conserva_curso(self):

        self.registrar_profesor()
        self.preparar_curso()

        respuesta = self.solicitar(
            "PUT", self.ruta, self.actualizacion
        )

        self.verificar_respuesta(respuesta, 200)

        respuesta = self.solicitar(
            "GET", "/cursos/CUR-001"
        )

        self.verificar_respuesta(respuesta, 200)

        profesor = respuesta.contenido["datos"]["profesor"]

        self.assertEqual(
            profesor["nombre"],
            "Profesor Actualizado"
        )

        self.assertEqual(profesor["codigo"], 1002)

    # Eliminacion

    def test_eliminar_profesor(self):

        self.registrar_profesor()

        respuesta = self.solicitar("DELETE", self.ruta)

        self.verificar_respuesta(respuesta, 200)

        self.assertEqual(
            respuesta.contenido["datos"],
            {"documento": 123456789}
        )

    def test_consultar_profesor_eliminado(self):

        self.registrar_profesor()

        self.solicitar("DELETE", self.ruta)

        with self.assertRaises(RecursoNoEncontrado):

            self.solicitar("GET", self.ruta)

    def test_eliminar_profesor_inexistente(self):

        with self.assertRaises(RecursoNoEncontrado):

            self.solicitar("DELETE", self.ruta)

    def test_eliminar_documento_invalido(self):

        with self.assertRaises(DatosInvalidos):

            self.solicitar(
                "DELETE", "/profesores/ABC"
            )

    def test_eliminar_profesor_dos_veces(self):

        self.registrar_profesor()

        respuesta = self.solicitar("DELETE", self.ruta)

        self.verificar_respuesta(respuesta, 200)

        with self.assertRaises(RecursoNoEncontrado):

            self.solicitar("DELETE", self.ruta)

    def test_eliminar_profesor_con_curso(self):

        self.registrar_profesor()
        self.preparar_curso()

        with self.assertRaises(Conflicto):

            self.solicitar("DELETE", self.ruta)

        respuesta = self.solicitar("GET", self.ruta)

        self.verificar_respuesta(respuesta, 200)

    def test_listar_despues_de_eliminar(self):

        self.registrar_profesor()

        self.solicitar("DELETE", self.ruta)

        respuesta = self.solicitar("GET", "/profesores")

        self.verificar_respuesta(respuesta, 200)

        self.assertEqual(
            respuesta.contenido["datos"], []
        )

    def test_registrar_despues_de_eliminar(self):

        self.registrar_profesor()

        self.solicitar("DELETE", self.ruta)

        self.registrar_profesor()

        respuesta = self.solicitar("GET", self.ruta)

        self.verificar_respuesta(respuesta, 200)

    def test_eliminar_conserva_rol_aprendiz(self):

        self.registrar_profesor()

        aprendiz = {
            "nombre": self.profesor["nombre"],
            "documento": self.profesor["documento"],
            "edad": self.profesor["edad"],
            "telefono": "3001234567",
            "correo": "prueba@gmail.com",
            "direccion": "Calle 10"
        }

        respuesta = self.solicitar(
            "POST", "/aprendices", aprendiz
        )

        self.verificar_respuesta(respuesta, 201)

        respuesta = self.solicitar("DELETE", self.ruta)

        self.verificar_respuesta(respuesta, 200)

        respuesta = self.solicitar(
            "GET", "/aprendices/123456789"
        )

        self.verificar_respuesta(respuesta, 200)

        self.assertEqual(
            respuesta.contenido["datos"],
            aprendiz
        )


if __name__ == "__main__":

    unittest.main()
