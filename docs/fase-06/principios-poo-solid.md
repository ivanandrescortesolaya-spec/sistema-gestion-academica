# Programación orientada a objetos y principios SOLID

## 1. Objetivo y alcance

Relacionar conceptos de POO y SOLID con clases concretas del código, describiendo el grado que la implementación evidencia.

## 2. Requisitos o conceptos previos

El proyecto modela personas, cursos, inscripciones y calificaciones; separa coordinación, presentación y persistencia.

## 3. Desarrollo paso a paso

### POO

| Concepto | Ejemplo real |
|---|---|
| Encapsulamiento | `Curso` mantiene `__codigo`, `__duracion_horas` y `__profesor` detrás de propiedades y setters que validan valores. |
| Abstracción | `Persona` define comportamientos comunes y `Protocol` como `IGestionCursos` expone operaciones esperadas sin fijar almacenamiento. |
| Herencia | `Profesor` y `Aprendiz` derivan de `Persona`; implementan su rol e información específica. |
| Polimorfismo | `GestionAcademica` usa contratos de gestión y recibe gestores en memoria o repositorios MySQL con las operaciones requeridas. |

### SOLID

| Principio | Aplicación y matiz |
|---|---|
| SRP | Servidor HTTP procesa protocolo, enrutador elige handler, controladores coordinan endpoints, serializadores convierten entidades y repositorios acceden a MySQL. La separación es observable, aunque no implica que cada clase tenga una única razón de cambio absoluta. |
| OCP | `Enrutador.registrar` permite agregar rutas y `GestionAcademica` acepta nuevas implementaciones compatibles. Añadir una entidad aún requiere cambios en varios puntos; no se afirma cierre absoluto. |
| LSP | Profesor y Aprendiz especializan Persona; gestores/repositorios se consumen por Protocol. La sustitución es intención y patrón arquitectónico, no prueba formal de equivalencia de toda semántica. |
| ISP | Contratos separados por área (`IGestionProfesores`, `IGestionAprendices`, `IGestionCursos`, `IGestionInscripciones`, `IGestionCalificaciones`) evitan un único contrato monolítico. |
| DIP | `GestionAcademica` depende de Protocols y la fábrica concreta inyecta los repositorios. Los controladores dependen de la fachada. |

## 4. Ejemplos y evidencias

```python
class GestionAcademica:
    def __init__(self, profesores: IGestionProfesores,
                 aprendices: IGestionAprendices,
                 cursos: IGestionCursos,
                 inscripciones: IGestionInscripciones,
                 calificaciones: IGestionCalificaciones, *,
                 entidades_persistidas: bool = False):
        ...
```

El constructor real recibe abstracciones de gestión y la [fábrica MySQL](../../persistencia/fabrica.py) pasa repositorios concretos.

## 5. Validación y limitaciones

Estos ejemplos describen estructuras existentes, no una certificación de cumplimiento total. Diferencias entre implementaciones deben evaluarse con pruebas y sus contratos.

## 6. Referencias internas

[Persona](../../personas/personas.py), [Profesor](../../personas/profesores.py), [Aprendiz](../../personas/aprendices.py), [Curso](../../cursos/curso.py), [contratos](../../cursos/gestion_cursos.py), [fachada](../../gestion_academica.py).
