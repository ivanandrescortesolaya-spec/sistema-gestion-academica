from personas.aprendices import Aprendiz
from persistencia.conexion import (
    ConexionMySQL,
    reintentar_interbloqueo
)
from persistencia.excepciones import ErrorIntegridad


class RepositorioAprendices:

    CONSULTA = """
        SELECT p.nombre, p.documento, p.edad,
               a.telefono, a.correo, a.direccion
        FROM aprendiz a
        INNER JOIN persona p
            ON p.id_persona = a.id_persona
    """

    def __init__(self, conexion: ConexionMySQL):
        self.__conexion = conexion

    @staticmethod
    def reconstruir(fila):
        return Aprendiz(
            nombre=fila["nombre"],
            documento=int(fila["documento"]),
            edad=fila["edad"],
            telefono=fila["telefono"],
            correo=fila["correo"],
            direccion=fila["direccion"]
        )

    @reintentar_interbloqueo
    def registrar(self, aprendiz: Aprendiz) -> bool:

        if not isinstance(aprendiz, Aprendiz):
            raise ValueError("Debe ingresar un aprendiz válido")

        try:
            with self.__conexion.transaccion() as conexion:
                cursor = conexion.cursor(dictionary=True)

                try:
                    cursor.execute("""
                        SELECT id_persona, nombre, edad
                        FROM persona
                        WHERE documento = %s
                        FOR UPDATE
                    """, (str(aprendiz.documento),))

                    persona = cursor.fetchone()

                    if persona is None:
                        cursor.execute("""
                            INSERT INTO persona
                                (documento, nombre, edad)
                            VALUES (%s, %s, %s)
                        """, (
                            str(aprendiz.documento),
                            aprendiz.nombre,
                            aprendiz.edad
                        ))

                        id_persona = cursor.lastrowid

                    else:
                        if (
                            persona["nombre"] != aprendiz.nombre
                            or persona["edad"] != aprendiz.edad
                        ):
                            raise ValueError(
                                "Los datos de la persona no coinciden"
                            )

                        id_persona = persona["id_persona"]

                    cursor.execute("""
                        INSERT INTO aprendiz
                            (id_persona, telefono,
                             correo, direccion)
                        VALUES (%s, %s, %s, %s)
                    """, (
                        id_persona,
                        aprendiz.telefono,
                        aprendiz.correo,
                        aprendiz.direccion
                    ))

                finally:
                    cursor.close()

        except ErrorIntegridad as error:
            raise ValueError(
                "Aprendiz duplicado o restricción incumplida"
            ) from error

        return True

    def buscar_documento(self, documento: int):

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

    def listar(self) -> list[Aprendiz]:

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
    def actualizar(self, aprendiz: Aprendiz) -> bool:
        if not isinstance(aprendiz, Aprendiz):
            raise ValueError("Debe ingresar un aprendiz válido")
        try:
            with self.__conexion.transaccion() as conexion:
                cursor = conexion.cursor()
                try:
                    cursor.execute("SELECT id_persona FROM persona WHERE documento = %s FOR UPDATE", (str(aprendiz.documento),))
                    fila = cursor.fetchone()
                    if not isinstance(fila, (tuple, list)):
                        return False
                    identificador = fila[0]
                    cursor.execute("SELECT id_persona FROM aprendiz WHERE id_persona = %s FOR UPDATE", (identificador,))
                    if cursor.fetchone() is None:
                        return False
                    cursor.execute("UPDATE persona SET nombre = %s, edad = %s WHERE id_persona = %s", (aprendiz.nombre, aprendiz.edad, identificador))
                    cursor.execute("UPDATE aprendiz SET telefono = %s, correo = %s, direccion = %s WHERE id_persona = %s", (aprendiz.telefono, aprendiz.correo, aprendiz.direccion, identificador))
                    return True
                finally:
                    cursor.close()
        except ErrorIntegridad as error:
            raise ValueError("Restricción de aprendiz incumplida") from error

    @reintentar_interbloqueo
    def eliminar(self, documento: int) -> bool:
        try:
            with self.__conexion.transaccion() as conexion:
                cursor = conexion.cursor()
                try:
                    cursor.execute("SELECT id_persona FROM persona WHERE documento = %s FOR UPDATE", (str(documento),))
                    fila = cursor.fetchone()
                    if not isinstance(fila, (tuple, list)):
                        return False
                    identificador = fila[0]
                    cursor.execute("SELECT id_persona FROM aprendiz WHERE id_persona = %s FOR UPDATE", (identificador,))
                    if cursor.fetchone() is None:
                        return False
                    cursor.execute("SELECT id_inscripcion FROM inscripcion WHERE id_aprendiz = %s LIMIT 1 FOR UPDATE", (identificador,))
                    if cursor.fetchone() is not None:
                        raise ValueError("No se puede eliminar un aprendiz con inscripciones")
                    cursor.execute("DELETE FROM aprendiz WHERE id_persona = %s", (identificador,))
                    cursor.execute("SELECT id_persona FROM profesor WHERE id_persona = %s FOR UPDATE", (identificador,))
                    if cursor.fetchone() is None:
                        cursor.execute("DELETE FROM persona WHERE id_persona = %s", (identificador,))
                    return True
                finally:
                    cursor.close()
        except ErrorIntegridad as error:
            raise ValueError("No se puede eliminar un aprendiz con relaciones existentes") from error
