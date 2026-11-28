from datetime import date

from personas.profesores import Profesor
from personas.aprendices import Aprendiz

from personas.gestion_profesores import IGestionProfesores
from personas.gestion_aprendices import IGestionAprendices

from cursos.curso import Curso
from cursos.gestion_cursos import IGestionCursos

from inscripciones.inscripcion import Inscripcion
from inscripciones.gestion_inscripciones import IGestionInscripciones

from calificaciones.calificacion import Calificacion
from calificaciones.gestion_calificaciones import IGestionCalificaciones


class GestionAcademica:

    def __init__(
        self,
        profesores: IGestionProfesores,
        aprendices: IGestionAprendices,
        cursos: IGestionCursos,
        inscripciones: IGestionInscripciones,
        calificaciones: IGestionCalificaciones,
        *,
        entidades_persistidas: bool = False
    ):

        self.__profesores: IGestionProfesores = profesores
        self.__aprendices: IGestionAprendices = aprendices
        self.__cursos: IGestionCursos = cursos
        self.__inscripciones: IGestionInscripciones = inscripciones
        self.__calificaciones: IGestionCalificaciones = calificaciones
        self.__entidades_persistidas = entidades_persistidas

    # Gestion de profesores

    def registrar_profesor(
        self, profesor: Profesor
    ) -> bool:

        return self.__profesores.registrar(profesor)

    def buscar_profesor(
        self, documento: int
    ) -> Profesor | None:

        return self.__profesores.buscar_por_documento(
            documento
        )

    def buscar_profesor_por_codigo(
        self, codigo: int
    ) -> Profesor | None:

        return self.__profesores.buscar_por_codigo(
            codigo
        )

    def listar_profesores(self) -> list[Profesor]:

        return self.__profesores.listar()

    def actualizar_profesor(
        self, profesor: Profesor
    ) -> bool:

        if not isinstance(profesor, Profesor):
            raise ValueError(
                "Debe ingresar un profesor válido"
            )

        actualizado = self.__profesores.actualizar(
            profesor
        )

        if actualizado and not self.__entidades_persistidas:

            aprendiz = self.buscar_aprendiz(
                profesor.documento
            )

            if aprendiz is not None:
                aprendiz.nombre = profesor.nombre
                aprendiz.edad = profesor.edad

        return actualizado

    def eliminar_profesor(
        self, documento: int
    ) -> bool:

        if self.buscar_profesor(documento) is None:
            return False

        cursos = self.consultar_cursos_profesor(
            documento
        )

        if cursos:
            raise ValueError(
                "No se puede eliminar un profesor "
                "con cursos asignados"
            )

        return self.__profesores.eliminar(
            documento
        )

    # Gestion de aprendices

    def registrar_aprendiz(self, aprendiz: Aprendiz):
        return self.__aprendices.registrar(aprendiz)

    def buscar_aprendiz(self, documento: int):
        return self.__aprendices.buscar_documento(documento)

    def listar_aprendices(self):
        return self.__aprendices.listar()

    def actualizar_aprendiz(self, aprendiz: Aprendiz) -> bool:
        if not isinstance(aprendiz, Aprendiz):
            raise ValueError("Debe ingresar un aprendiz válido")
        actualizado = self.__aprendices.actualizar(aprendiz)
        if actualizado and not self.__entidades_persistidas:
            profesor = self.buscar_profesor(aprendiz.documento)
            if profesor is not None:
                profesor.nombre = aprendiz.nombre
                profesor.edad = aprendiz.edad
        return actualizado

    def eliminar_aprendiz(self, documento: int) -> bool:
        if self.buscar_aprendiz(documento) is None:
            return False
        if self.consultar_inscripciones_aprendiz(documento):
            raise ValueError("No se puede eliminar un aprendiz con inscripciones")
        return self.__aprendices.eliminar(documento)

    # Gestion de cursos

    def registrar_curso(self, curso: Curso):
        return self.__cursos.registrar(curso)

    def buscar_curso(self, codigo: str):
        return self.__cursos.buscar_por_codigo(codigo)

    def listar_cursos(self):
        return self.__cursos.listar()

    def asignar_profesor(self, codigo: str, documento: int):
        profesor = self.buscar_profesor(documento)

        if profesor is None:
            raise ValueError("El profesor no está registrado")

        return self.__cursos.asignar_profesor(codigo, profesor)

    def consultar_cursos_profesor(self, documento: int):
        return self.__cursos.buscar_por_profesor(documento)

    def consultar_aprendices_profesor(self, documento: int):
        if self.buscar_profesor(documento) is None:
            raise ValueError("El profesor no está registrado")

        cursos = self.consultar_cursos_profesor(documento)

        resultado = []

        for curso in cursos:
            resultado.append({
                "curso": curso,
                "aprendices": self.consultar_aprendices_curso(
                    curso.codigo
                )
            })

        return resultado

    def actualizar_curso(self, curso: Curso) -> bool:
        if not isinstance(curso, Curso):
            raise ValueError("Debe ingresar un curso válido")
        return self.__cursos.actualizar(curso)

    def eliminar_curso(self, codigo: str) -> bool:
        if self.buscar_curso(codigo) is None:
            return False
        if self.consultar_inscripciones_curso(codigo):
            raise ValueError("No se puede eliminar un curso con inscripciones")
        return self.__cursos.eliminar(codigo)

    # Gestion de inscripciones

    def registrar_inscripcion(self, inscripcion: Inscripcion):
        if not isinstance(inscripcion, Inscripcion):
            raise ValueError("Debe ingresar una inscripción válida")

        aprendiz = self.buscar_aprendiz(
            inscripcion.aprendiz.documento
        )

        if aprendiz is None:
            raise ValueError("El aprendiz no está registrado")

        curso = self.buscar_curso(inscripcion.curso.codigo)

        if curso is None:
            raise ValueError("El curso no está registrado")

        if (
            not self.__entidades_persistidas
            and aprendiz is not inscripcion.aprendiz
        ):
            raise ValueError(
                "Debe utilizar el aprendiz registrado"
            )

        if (
            not self.__entidades_persistidas
            and curso is not inscripcion.curso
        ):
            raise ValueError(
                "Debe utilizar el curso registrado"
            )

        if self.__entidades_persistidas:
            inscripcion = Inscripcion(
                codigo=inscripcion.codigo,
                aprendiz=aprendiz,
                curso=curso,
                fecha_inscripcion=inscripcion.fecha_inscripcion,
                estado=inscripcion.estado
            )

        return self.__inscripciones.registrar(inscripcion)

    def buscar_inscripcion(self, codigo: str):
        return self.__inscripciones.buscar_por_codigo(codigo)

    def cancelar_inscripcion(self, codigo: str):
        return self.__inscripciones.cancelar(codigo)

    def finalizar_inscripcion(self, codigo: str):
        return self.__inscripciones.finalizar(codigo)

    def listar_inscripciones(self):
        return self.__inscripciones.listar()

    def consultar_inscripciones_aprendiz(self, documento: int):
        return self.__inscripciones.buscar_por_aprendiz(documento)

    def consultar_inscripciones_curso(self, codigo_curso: str):
        return self.__inscripciones.buscar_por_curso(codigo_curso)

    def consultar_cursos_aprendiz(self, documento: int):
        if self.buscar_aprendiz(documento) is None:
            raise ValueError("El aprendiz no está registrado")

        inscripciones = self.consultar_inscripciones_aprendiz(
            documento
        )

        return [
            inscripcion.curso
            for inscripcion in inscripciones
        ]

    def consultar_aprendices_curso(self, codigo_curso: str):
        if self.buscar_curso(codigo_curso) is None:
            raise ValueError("El curso no está registrado")

        inscripciones = self.consultar_inscripciones_curso(
            codigo_curso
        )

        return [
            inscripcion.aprendiz
            for inscripcion in inscripciones
        ]

    def actualizar_inscripcion(self, codigo: str, fecha: date) -> bool:
        if type(fecha) is not date or fecha.year < 1000:
            raise ValueError("Fecha de inscripción inválida")
        return self.__inscripciones.actualizar_fecha(codigo, fecha)

    def eliminar_inscripcion(self, codigo: str) -> bool:
        if self.buscar_inscripcion(codigo) is None:
            return False
        if self.consultar_calificaciones_inscripcion(codigo):
            raise ValueError("No se puede eliminar una inscripción con calificaciones")
        return self.__inscripciones.eliminar(codigo)

    # Gestion de calificaciones

    def registrar_calificacion(self, calificacion: Calificacion):
        if not isinstance(calificacion, Calificacion):
            raise ValueError("Debe ingresar una calificación válida")

        inscripcion = self.buscar_inscripcion(
            calificacion.inscripcion.codigo
        )

        if inscripcion is None:
            raise ValueError("La inscripción no está registrada")

        if (
            not self.__entidades_persistidas
            and inscripcion is not calificacion.inscripcion
        ):
            raise ValueError(
                "Debe utilizar la inscripción registrada"
            )

        if self.__entidades_persistidas:
            calificacion = Calificacion(
                codigo=calificacion.codigo,
                inscripcion=inscripcion,
                nota=calificacion.nota,
                fecha=calificacion.fecha
            )

        return self.__calificaciones.registrar(calificacion)

    def buscar_calificacion(self, codigo: str):
        return self.__calificaciones.buscar_por_codigo(codigo)

    def listar_calificaciones(self):
        return self.__calificaciones.listar()

    def modificar_calificacion(self, codigo: str, nueva_nota: float):
        return self.__calificaciones.modificar_calificacion(
            codigo,
            nueva_nota
        )

    def eliminar_calificacion(self, codigo: str) -> bool:
        actual = self.buscar_calificacion(codigo)
        if actual is None:
            return False
        inscripcion = self.buscar_inscripcion(actual.inscripcion.codigo)
        if inscripcion is None or inscripcion.estado != "Activa":
            raise ValueError("La inscripción no está activa")
        return self.__calificaciones.eliminar(codigo)

    # Consultas academicas

    def consultar_calificaciones_aprendiz(self, documento: int):
        return self.__calificaciones.buscar_por_aprendiz(documento)

    def consultar_calificaciones_curso(self, codigo_curso: str):
        return self.__calificaciones.buscar_por_curso(codigo_curso)

    def consultar_calificaciones_inscripcion(
        self,
        codigo_inscripcion: str
    ):
        return self.__calificaciones.buscar_por_inscripcion(
            codigo_inscripcion
        )

    def calcular_promedio(self, codigo_inscripcion: str):
        if self.buscar_inscripcion(codigo_inscripcion) is None:
            raise ValueError("La inscripción no está registrada")

        return self.__calificaciones.calcular_promedio(
            codigo_inscripcion
        )

    def obtener_estado_academico(self, codigo_inscripcion: str):
        if self.buscar_inscripcion(codigo_inscripcion) is None:
            raise ValueError("La inscripción no está registrada")

        return self.__calificaciones.obtener_estado_academico(
            codigo_inscripcion
        )

    def consultar_rendimiento_inscripcion(
        self,
        codigo_inscripcion: str
    ):
        inscripcion = self.buscar_inscripcion(
            codigo_inscripcion
        )

        if inscripcion is None:
            raise ValueError("La inscripción no está registrada")

        calificaciones = self.consultar_calificaciones_inscripcion(
            codigo_inscripcion
        )

        if not calificaciones:
            return {
                "inscripcion": codigo_inscripcion,
                "aprendiz": inscripcion.aprendiz.nombre,
                "curso": inscripcion.curso.nombre,
                "notas": [],
                "promedio": None,
                "estado": "Pendiente"
            }

        return self.__calificaciones.consultar_rendimiento(
            codigo_inscripcion
        )

    def consultar_rendimiento_aprendiz(self, documento: int):
        if self.buscar_aprendiz(documento) is None:
            raise ValueError("El aprendiz no está registrado")

        inscripciones = self.consultar_inscripciones_aprendiz(
            documento
        )

        return [
            self.consultar_rendimiento_inscripcion(
                inscripcion.codigo
            )
            for inscripcion in inscripciones
        ]

    def consultar_rendimiento_curso(self, codigo_curso: str):
        if self.buscar_curso(codigo_curso) is None:
            raise ValueError("El curso no está registrado")

        inscripciones = self.consultar_inscripciones_curso(
            codigo_curso
        )

        return [
            self.consultar_rendimiento_inscripcion(
                inscripcion.codigo
            )
            for inscripcion in inscripciones
        ]

    # Reporte de calificaciones

    def generar_reporte_calificaciones(self):
        calificaciones = self.listar_calificaciones()

        if not calificaciones:
            return "No hay calificaciones registradas"

        notas = [
            calificacion.nota
            for calificacion in calificaciones
        ]

        promedio = sum(notas) / len(notas)

        reporte = [
            "========== REPORTE DE CALIFICACIONES ==========",
            f"Total de calificaciones: {len(notas)}",
            f"Promedio general: {promedio:.2f}",
            f"Nota más alta: {max(notas):.2f}",
            f"Nota más baja: {min(notas):.2f}",
            "",
            "DETALLE DE CALIFICACIONES"
        ]

        for calificacion in calificaciones:
            reporte.append(
                calificacion.mostrar_informacion()
            )

            reporte.append(
                "----------------------------------------"
            )

        return "\n".join(reporte)

    # Resumen academico

    def obtener_resumen(self):
        return {
            "profesores": len(self.listar_profesores()),
            "aprendices": len(self.listar_aprendices()),
            "cursos": len(self.listar_cursos()),
            "inscripciones": len(self.listar_inscripciones()),
            "calificaciones": len(self.listar_calificaciones())
        }
