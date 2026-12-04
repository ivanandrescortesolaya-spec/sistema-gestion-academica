from collections.abc import MutableSequence
from typing import Protocol, Optional

from personas.profesores import Profesor


class IGestionProfesores(Protocol):

    def registrar(self, profesor: Profesor) -> bool:
        ...

    def buscar_por_documento(
        self, documento: int
    ) -> Optional[Profesor]:
        ...

    def buscar_por_codigo(
        self, codigo: int
    ) -> Optional[Profesor]:
        ...

    def listar(self) -> list[Profesor]:
        ...

    def actualizar(self, profesor: Profesor) -> bool:
        ...

    def eliminar(self, documento: int) -> bool:
        ...


class Gestion_profesores:

    def __init__(
        self,
        almacenamiento: Optional[MutableSequence[Profesor]] = None
    ):
        self.__profesores: MutableSequence[Profesor] = (
            almacenamiento if almacenamiento is not None else []
        )

    def buscar_por_documento(
        self, documento: int
    ) -> Optional[Profesor]:

        for profesor in self.__profesores:
            if profesor.documento == documento:
                return profesor

        return None

    def buscar_por_codigo(
        self, codigo: int
    ) -> Optional[Profesor]:

        for profesor in self.__profesores:
            if profesor.codigo == codigo:
                return profesor

        return None

    def registrar(self, profesor: Profesor) -> bool:

        if not isinstance(profesor, Profesor):
            raise ValueError(
                "Debes registrar un profesor válido"
            )

        if self.buscar_por_documento(
            profesor.documento
        ) is not None:
            raise ValueError(
                "Ya existe un profesor con ese documento"
            )

        if self.buscar_por_codigo(
            profesor.codigo
        ) is not None:
            raise ValueError(
                "Ya existe un profesor con ese código"
            )

        self.__profesores.append(profesor)

        return True

    def actualizar(self, profesor: Profesor) -> bool:

        if not isinstance(profesor, Profesor):
            raise ValueError(
                "Debes ingresar un profesor válido"
            )

        registrado = self.buscar_por_documento(
            profesor.documento
        )

        if registrado is None:
            return False

        otro_profesor = self.buscar_por_codigo(
            profesor.codigo
        )

        if (
            otro_profesor is not None
            and otro_profesor.documento != profesor.documento
        ):
            raise ValueError(
                "Ya existe un profesor con ese código"
            )

        registrado.nombre = profesor.nombre
        registrado.edad = profesor.edad
        registrado.profesion = profesor.profesion
        registrado.codigo = profesor.codigo
        registrado.especialidad = profesor.especialidad

        return True

    def eliminar(self, documento: int) -> bool:

        profesor = self.buscar_por_documento(documento)

        if profesor is None:
            return False

        self.__profesores.remove(profesor)

        return True

    def mostrar(self, profesor: Profesor):

        print("Información del profesor:")
        print(profesor.mostrar_informacion())

    def listar(self) -> list[Profesor]:

        return list(self.__profesores)