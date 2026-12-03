# Manual técnico

## 1. Objetivo y alcance

Describe las piezas del sistema integrado con referencias a su implementación en Python y MySQL.

## 2. Requisitos o conceptos previos

Conocer los módulos de dominio y la separación entre gestores en memoria y repositorios persistentes. La aplicación integrada usa repositorios MySQL.

## 3. Desarrollo paso a paso

### Entidades, fachada y contratos

`Persona` es abstracta y `Profesor`/`Aprendiz` especializan sus datos; `Curso`, `Inscripcion` y `Calificacion` representan el resto del dominio. Propiedades y setters validan invariantes en [personas](../../personas/), [cursos](../../cursos/), [inscripciones](../../inscripciones/) y [calificaciones](../../calificaciones/).

`GestionAcademica` ([archivo](../../gestion_academica.py)) recibe cinco contratos Protocol (`IGestionProfesores`, `IGestionAprendices`, `IGestionCursos`, `IGestionInscripciones`, `IGestionCalificaciones`) y coordina las operaciones. Las clases `Gestion_*` de cada módulo son implementaciones en memoria; `Repositorio*` son implementaciones persistentes.

### Fábrica y conexión

`crear_sistema_mysql(pruebas=False)` en [fabrica.py](../../persistencia/fabrica.py) carga `ConfiguracionBD`, verifica conexión y construye repositorios inyectados a `GestionAcademica(entidades_persistidas=True)`. `ConfiguracionBD.desde_entorno(pruebas=True)` selecciona exclusivamente nombre/usuario de la base de pruebas esperada. `main.py` utiliza la base principal; las pruebas solicitan el modo de pruebas en su configuración.

`ConexionMySQL.transaccion()` abre conexión sin autocommit, hace commit al terminar y rollback ante excepción, mapea errores MySQL a excepciones de persistencia y siempre cierra la conexión. El decorador `reintentar_interbloqueo` limita intentos a cinco, con espera exponencial y jitter, para operaciones decoradas.

Ejemplo representativo:

```python
with conexion.transaccion() as cnx:
    cursor = cnx.cursor()
    cursor.execute("SELECT 1")
```

Este patrón aparece en `ConexionMySQL.verificar_conexion`; los repositorios consultan y modifican en ese context manager. Operaciones sensibles usan `SELECT ... FOR UPDATE` para bloquear filas relacionadas hasta concluir la transacción.

### API, validación y respuestas

`main_api.py` crea el sistema persistente y servidor. `api/rutas.py` registra handlers; `api/enrutador.py` resuelve método/ruta; seis controladores delegan a `GestionAcademica`; `api/validaciones.py` valida entrada y `api/serializadores.py` convierte entidades a objetos JSON. `api/respuestas.py` define la envoltura `{exito, mensaje, datos}` y `api/servidor.py` lee JSON, gestiona HTTP y traduce errores.

El manejador rechaza JSON mal formado/duplicado, exige objeto JSON y `Content-Type: application/json` para POST/PUT/PATCH, limita cuerpo a 1 MiB y espera de socket a 15 s. Errores de validación, recurso ausente, conflicto, método y persistencia se traducen a respuestas HTTP según las excepciones API y de persistencia.

### Restricciones de datos

Las actualizaciones ordinarias preservan identificadores: documento de persona, códigos de curso/inscripción/calificación. Profesor permite cambiar datos personales y profesionales; aprendiz sus datos personales/contacto; curso nombre/descripción/duración/modalidad; inscripción fecha cuando activa; calificación nota cuando la inscripción está activa. Profesor asignado y estado de inscripción usan operaciones dedicadas.

Las eliminaciones se condicionan: profesor sin cursos, aprendiz/curso sin inscripciones, inscripción activa sin calificaciones y calificación asociada a inscripción activa. MySQL añade claves foráneas `RESTRICT`, unicidad y checks. Las pruebas usan `sistema_gestion_academica_test`; no ejecutar pruebas destructivas contra la principal.

## 4. Ejemplos y evidencias

Fragmento de inyección de dependencias (uso real):

```python
return GestionAcademica(
    profesores=RepositorioProfesores(conexion),
    aprendices=RepositorioAprendices(conexion),
    cursos=RepositorioCursos(conexion),
    inscripciones=RepositorioInscripciones(conexion),
    calificaciones=RepositorioCalificaciones(conexion),
    entidades_persistidas=True,
)
```

El fragmento refleja `persistencia/fabrica.py`.

## 5. Validación y limitaciones

La semántica exacta de errores depende de cada controlador y operación. Los bloqueos y reintentos reducen efectos de interbloqueos contemplados, pero no garantizan ausencia general de carreras. La selección de base de pruebas está protegida por nombres de base y usuario esperados, y no se activa por opción de consola.

## 6. Referencias internas

[Arquitectura de persistencia](../fase-03/arquitectura-persistencia.md), [arquitectura API](../fase-04/arquitectura-api.md), [conexión](../../persistencia/conexion.py), [configuración](../../persistencia/configuracion.py), [rutas](../../api/rutas.py), [servidor](../../api/servidor.py).
