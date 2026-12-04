from typing import Any

from personas.profesores import Profesor

from persistencia.conexion import (
    ConexionMySQL,
    reintentar_interbloqueo
)

from persistencia.excepciones import ErrorIntegridad


class RepositorioProfesores:

    CONSULTA = """
        SELECT p.nombre, p.documento, p.edad,
               pr.profesion, pr.codigo, pr.especialidad
        FROM profesor pr
        INNER JOIN persona p
            ON p.id_persona = pr.id_persona
    """

    def __init__(self, conexion: ConexionMySQL):

        self.__conexion = conexion

    @staticmethod
    def validar_fila(fila: object) -> dict[str, Any]:
        if not isinstance(fila, dict):
            raise TypeError("Se esperaba una fila de tipo diccionario")
        return fila

    @staticmethod
    def validar_id(valor: object) -> int:
        if not isinstance(valor, int) or isinstance(valor, bool) or valor <= 0:
            raise TypeError("Identificador de persona inválido")
        return valor

    @staticmethod
    def reconstruir(fila: object) -> Profesor:
        fila = RepositorioProfesores.validar_fila(fila)

        return Profesor(
            nombre=fila["nombre"],
            documento=int(fila["documento"]),
            edad=fila["edad"],
            profesion=fila["profesion"],
            codigo=fila["codigo"],
            especialidad=fila["especialidad"]
        )

    @reintentar_interbloqueo
    def registrar(self, profesor: Profesor) -> bool:

        if not isinstance(profesor, Profesor):
            raise ValueError(
                "Debe ingresar un profesor válido"
            )

        try:

            with self.__conexion.transaccion() as conexion:

                cursor = conexion.cursor(dictionary=True)

                try:

                    cursor.execute("""
                        SELECT id_persona, nombre, edad
                        FROM persona
                        WHERE documento = %s
                        FOR UPDATE
                    """, (str(profesor.documento),))

                    persona = cursor.fetchone()

                    if persona is None:

                        cursor.execute("""
                            INSERT INTO persona
                                (documento, nombre, edad)
                            VALUES (%s, %s, %s)
                        """, (
                            str(profesor.documento),
                            profesor.nombre,
                            profesor.edad
                        ))

                        id_persona = self.validar_id(cursor.lastrowid)

                    else:

                        persona = self.validar_fila(persona)

                        if (
                            persona["nombre"] != profesor.nombre
                            or persona["edad"] != profesor.edad
                        ):
                            raise ValueError(
                                "Los datos de la persona no coinciden"
                            )

                        id_persona = self.validar_id(self.validar_fila(persona)["id_persona"])

                    cursor.execute("""
                        INSERT INTO profesor
                            (id_persona, codigo,
                             profesion, especialidad)
                        VALUES (%s, %s, %s, %s)
                    """, (
                        id_persona,
                        profesor.codigo,
                        profesor.profesion,
                        profesor.especialidad
                    ))

                finally:

                    cursor.close()

        except ErrorIntegridad as error:

            raise ValueError(
                "Profesor duplicado o restricción incumplida"
            ) from error

        return True

    def buscar_por_documento(self, documento: int):

        with self.__conexion.transaccion() as conexion:

            cursor = conexion.cursor(dictionary=True)

            try:

                cursor.execute(
                    self.CONSULTA + " WHERE p.documento = %s",
                    (str(documento),)
                )

                fila = cursor.fetchone()

                return self.reconstruir(fila) if fila else None

            finally:

                cursor.close()

    def buscar_por_codigo(
        self, codigo: int
    ) -> Profesor | None:

        with self.__conexion.transaccion() as conexion:

            cursor = conexion.cursor(dictionary=True)

            try:

                cursor.execute(
                    self.CONSULTA + " WHERE pr.codigo = %s",
                    (codigo,)
                )

                fila = cursor.fetchone()

                if fila is None:
                    return None

                return self.reconstruir(fila)

            finally:

                cursor.close()

    def listar(self) -> list[Profesor]:

        with self.__conexion.transaccion() as conexion:

            cursor = conexion.cursor(dictionary=True)

            try:

                cursor.execute(
                    self.CONSULTA + " ORDER BY p.id_persona"
                )

                return [
                    self.reconstruir(fila)
                    for fila in cursor.fetchall()
                ]

            finally:

                cursor.close()

    @reintentar_interbloqueo
    def actualizar(self, profesor: Profesor) -> bool:

        if not isinstance(profesor, Profesor):
            raise ValueError(
                "Debe ingresar un profesor válido"
            )

        try:

            with self.__conexion.transaccion() as conexion:

                cursor = conexion.cursor(dictionary=True)

                try:

                    cursor.execute("""
                        SELECT id_persona
                        FROM persona
                        WHERE documento = %s
                        FOR UPDATE
                    """, (str(profesor.documento),))

                    persona = cursor.fetchone()

                    if persona is None:
                        return False

                    id_persona = self.validar_id(self.validar_fila(persona)["id_persona"])

                    cursor.execute("""
                        SELECT id_persona
                        FROM profesor
                        WHERE id_persona = %s
                        FOR UPDATE
                    """, (id_persona,))

                    if cursor.fetchone() is None:
                        return False

                    cursor.execute("""
                        UPDATE persona
                        SET nombre = %s,
                            edad = %s
                        WHERE id_persona = %s
                    """, (
                        profesor.nombre,
                        profesor.edad,
                        id_persona
                    ))

                    cursor.execute("""
                        UPDATE profesor
                        SET profesion = %s,
                            codigo = %s,
                            especialidad = %s
                        WHERE id_persona = %s
                    """, (
                        profesor.profesion,
                        profesor.codigo,
                        profesor.especialidad,
                        id_persona
                    ))

                    return True

                finally:

                    cursor.close()

        except ErrorIntegridad as error:

            raise ValueError(
                "Código de profesor duplicado "
                "o restricción incumplida"
            ) from error

    @reintentar_interbloqueo
    def eliminar(self, documento: int) -> bool:

        try:

            with self.__conexion.transaccion() as conexion:

                cursor = conexion.cursor(dictionary=True)

                try:

                    cursor.execute("""
                        SELECT id_persona
                        FROM persona
                        WHERE documento = %s
                        FOR UPDATE
                    """, (str(documento),))

                    persona = cursor.fetchone()

                    if persona is None:
                        return False

                    id_persona = self.validar_id(self.validar_fila(persona)["id_persona"])

                    cursor.execute("""
                        SELECT id_persona
                        FROM profesor
                        WHERE id_persona = %s
                        FOR UPDATE
                    """, (id_persona,))

                    if cursor.fetchone() is None:
                        return False

                    cursor.execute("""
                        SELECT id_curso
                        FROM curso
                        WHERE id_profesor = %s
                        LIMIT 1
                        FOR UPDATE
                    """, (id_persona,))

                    if cursor.fetchone() is not None:

                        raise ValueError(
                            "No se puede eliminar un profesor "
                            "con cursos asignados"
                        )

                    cursor.execute("""
                        DELETE FROM profesor
                        WHERE id_persona = %s
                    """, (id_persona,))

                    cursor.execute("""
                        SELECT id_persona
                        FROM aprendiz
                        WHERE id_persona = %s
                        FOR UPDATE
                    """, (id_persona,))

                    if cursor.fetchone() is None:

                        cursor.execute("""
                            DELETE FROM persona
                            WHERE id_persona = %s
                        """, (id_persona,))

                    return True

                finally:

                    cursor.close()

        except ErrorIntegridad as error:

            raise ValueError(
                "No se puede eliminar el profesor "
                "porque tiene registros relacionados"
            ) from error
