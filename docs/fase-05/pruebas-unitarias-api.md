# Pruebas unitarias y funcionales de la API REST

## 1. Introducción

Las pruebas unitarias y funcionales verifican los componentes
de la API REST del Sistema de Gestión Académica.

Se utiliza unittest como herramienta de automatización y
gestores en memoria para evaluar la lógica académica sin
depender de una base de datos externa.

También se incluyen pruebas funcionales del servidor HTTP
que utilizan conexiones locales reales.

## 2. Objetivo

Comprobar el comportamiento de los componentes de la API,
las reglas de negocio, las validaciones y las respuestas
HTTP mediante escenarios automatizados.

## 3. Organización de archivos

```text
tests/
└── api_rest/
    ├── __init__.py
    ├── test_aprendices.py
    ├── test_calificaciones.py
    ├── test_cursos.py
    ├── test_enrutador.py
    ├── test_errores_http.py
    ├── test_excepciones.py
    ├── test_inscripciones.py
    ├── test_profesores.py
    ├── test_reportes.py
    ├── test_respuestas.py
    ├── test_serializadores.py
    ├── test_servidor.py
    └── test_validaciones.py
```

## 4. Infraestructura reutilizable

### 4.1. BasePruebasAPI

La clase BasePruebasAPI centraliza la preparación del
entorno de pruebas.

Sus responsabilidades incluyen:

- Crear una instancia de GestionAcademica.
- Inicializar los gestores en memoria.
- Construir el enrutador.
- Ejecutar solicitudes directamente sobre el enrutador.
- Verificar la estructura de las respuestas.

Cada prueba dispone de un entorno preparado para evitar
dependencias innecesarias entre casos.

### 4.2. BasePruebasHTTP

La clase BasePruebasHTTP amplía la infraestructura de pruebas
para realizar solicitudes HTTP reales.

Sus responsabilidades incluyen:

- Crear un servidor HTTP temporal.
- Utilizar un puerto disponible asignado automáticamente.
- Ejecutar el servidor en un hilo independiente.
- Enviar solicitudes mediante urllib.
- Interpretar las respuestas JSON.
- Verificar encabezados y códigos de estado.
- Detener el servidor al finalizar las pruebas.

## 5. Distribución de pruebas

| Archivo | Cantidad |
|---|---:|
| test_aprendices.py | 17 |
| test_calificaciones.py | 28 |
| test_cursos.py | 22 |
| test_enrutador.py | 15 |
| test_errores_http.py | 36 |
| test_excepciones.py | 12 |
| test_inscripciones.py | 26 |
| test_profesores.py | 15 |
| test_reportes.py | 15 |
| test_respuestas.py | 17 |
| test_serializadores.py | 25 |
| test_servidor.py | 26 |
| test_validaciones.py | 43 |
| Total | 297 |

## 6. Pruebas de infraestructura

### 6.1. Enrutador

Archivo: test_enrutador.py.

Cantidad: 15 pruebas.

Evalúa el registro y resolución de rutas, los parámetros
dinámicos, los métodos HTTP y el tratamiento de solicitudes
que no corresponden a rutas disponibles.

### 6.2. Excepciones

Archivo: test_excepciones.py.

Cantidad: 12 pruebas.

Comprueba las excepciones personalizadas de la API y su
asociación con los códigos de estado HTTP correspondientes.

### 6.3. Respuestas

Archivo: test_respuestas.py.

Cantidad: 17 pruebas.

Verifica la construcción de respuestas exitosas, respuestas
de creación, respuestas de error y representación JSON.

### 6.4. Validaciones

Archivo: test_validaciones.py.

Cantidad: 43 pruebas.

Evalúa la validación de:

- Campos obligatorios y opcionales.
- Textos.
- Documentos de identificación.
- Números enteros.
- Códigos académicos.
- Calificaciones.
- Modalidades.
- Estados.
- Fechas.

### 6.5. Serializadores

Archivo: test_serializadores.py.

Cantidad: 25 pruebas.

Comprueba la transformación de las entidades académicas en
estructuras compatibles con JSON.

## 7. Pruebas de módulos académicos

### 7.1. Profesores

Archivo: test_profesores.py.

Cantidad: 15 pruebas.

Evalúa el registro, consulta, listado, validaciones,
duplicados y relaciones académicas de los profesores.

### 7.2. Aprendices

Archivo: test_aprendices.py.

Cantidad: 17 pruebas.

Comprueba el registro, consulta, listado, validaciones y
relaciones académicas de los aprendices.

### 7.3. Cursos

Archivo: test_cursos.py.

Cantidad: 22 pruebas.

Verifica las operaciones de registro, consulta, listado,
asignación de profesores y relaciones con otros módulos.

### 7.4. Inscripciones

Archivo: test_inscripciones.py.

Cantidad: 26 pruebas.

Evalúa el registro de inscripciones, duplicados, consultas,
transiciones de estado y rendimiento académico.

### 7.5. Calificaciones

Archivo: test_calificaciones.py.

Cantidad: 28 pruebas.

Comprueba el registro, consulta y modificación de notas,
validaciones y restricciones asociadas al estado de las
inscripciones.

### 7.6. Reportes

Archivo: test_reportes.py.

Cantidad: 15 pruebas.

Verifica la generación de reportes, resúmenes académicos
y consultas relacionadas con el rendimiento.

## 8. Pruebas HTTP

### 8.1. Servidor HTTP

Archivo: test_servidor.py.

Cantidad: 26 pruebas.

Comprueba el funcionamiento del servidor mediante
solicitudes HTTP reales sobre un entorno local.

### 8.2. Manejo de errores

Archivo: test_errores_http.py.

Cantidad: 36 pruebas.

Evalúa solicitudes inválidas, errores internos simulados,
formatos incorrectos y continuidad del servicio.

## 9. Códigos HTTP evaluados

| Código | Significado |
|---|---|
| 200 | Operación exitosa |
| 201 | Recurso creado |
| 400 | Solicitud incorrecta |
| 404 | Recurso no encontrado |
| 405 | Método no permitido |
| 408 | Tiempo de espera agotado |
| 409 | Conflicto |
| 413 | Contenido demasiado grande |
| 415 | Formato no soportado |
| 422 | Datos inválidos |
| 500 | Error interno |
| 503 | Servicio no disponible |

## 10. Estructura de respuestas

Las respuestas de la API utilizan una estructura uniforme.

Ejemplo de respuesta exitosa:

```json
{
    "exito": true,
    "mensaje": "Operación exitosa",
    "datos": {}
}
```

Ejemplo de respuesta de error:

```json
{
    "exito": false,
    "mensaje": "Recurso no encontrado",
    "datos": null
}
```

## 11. Correcciones realizadas

Durante la revisión se identificaron advertencias de análisis
estático relacionadas con respuestas HTTP que podían contener
un valor None.

Se incorporaron comprobaciones explícitas antes de acceder
a los elementos de dichas respuestas.

Archivos corregidos:

- tests/api_rest/test_servidor.py.
- tests/api_rest/test_errores_http.py.

Commit asociado:

```text
479291f fix: resolve optional response type errors in HTTP tests
```

Después de la corrección se ejecutaron nuevamente las
62 pruebas HTTP y la regresión existente.

Ambas ejecuciones finalizaron correctamente.

## 12. Ejecución

Ejecutar todas las pruebas de este paquete:

```bash
python3 -m unittest discover \
    -s tests/api_rest \
    -t . \
    -v
```

Ejecutar únicamente las pruebas de validaciones:

```bash
python3 -m unittest \
    tests.api_rest.test_validaciones \
    -v
```

Ejecutar las pruebas del servidor y manejo de errores:

```bash
python3 -m unittest \
    tests.api_rest.test_servidor \
    tests.api_rest.test_errores_http \
    -v
```

## 13. Resultados

| Grupo | Pruebas |
|---|---:|
| Infraestructura y componentes | 112 |
| Controladores académicos | 123 |
| Servidor HTTP y errores | 62 |
| Total | 297 |

Las 297 pruebas forman parte de la regresión completa de
587 pruebas aprobadas.

## 14. Conclusión

Las pruebas permiten verificar los componentes principales
de la API REST, sus reglas de negocio y el comportamiento
del servidor HTTP.

La infraestructura reutilizable facilita la incorporación
de nuevos casos y el mantenimiento de las pruebas.

## 15. Actualización posterior: pruebas unitarias y funcionales CRUD

La ampliación CRUD incorporada mediante el
Pull Request #24 complementa las pruebas
unitarias y funcionales desarrolladas durante
la implementación original de la fase 5.

Se conserva la infraestructura reutilizable
de pruebas y los gestores en memoria.

### 15.1. Objetivos adicionales

- Verificar las operaciones de actualización.
- Comprobar las operaciones de eliminación.
- Validar los campos modificables.
- Verificar la conservación de identificadores.
- Comprobar las restricciones académicas.
- Validar recursos inexistentes.
- Detectar regresiones en las consultas y reportes.

### 15.2. Infraestructura reutilizable

La clase BasePruebasAPI permite preparar
GestionAcademica utilizando gestores en memoria.

Las solicitudes pueden resolverse directamente
mediante el enrutador sin iniciar un servidor HTTP.

La clase BasePruebasHTTP permite comprobar
el comportamiento del servidor mediante
solicitudes HTTP reales.

Las pruebas directas del enrutador y las pruebas
HTTP constituyen niveles diferentes de validación.

### 15.3. Escenarios de profesores

| Escenario | Comportamiento esperado |
|---|---|
| Actualizar profesor existente | Operación exitosa. |
| Actualizar código profesional | Se conserva la unicidad. |
| Código profesional duplicado | Operación rechazada. |
| Buscar profesor por código | Profesor correspondiente. |
| Actualizar profesor inexistente | Recurso no encontrado. |
| Eliminar profesor sin cursos | Operación exitosa. |
| Eliminar profesor con cursos | Conflicto. |
| Consultar profesor eliminado | Recurso no encontrado. |

El documento del profesor permanece inmutable.

### 15.4. Escenarios de aprendices

| Escenario | Comportamiento esperado |
|---|---|
| Actualizar datos personales | Operación exitosa. |
| Actualizar datos de contacto | Operación exitosa. |
| Actualizar aprendiz inexistente | Recurso no encontrado. |
| Eliminar aprendiz sin inscripciones | Operación exitosa. |
| Eliminar aprendiz con inscripciones | Conflicto. |
| Consultar aprendiz eliminado | Recurso no encontrado. |

### 15.5. Escenarios de cursos

| Escenario | Comportamiento esperado |
|---|---|
| Actualizar nombre y descripción | Operación exitosa. |
| Actualizar duración y modalidad | Operación exitosa. |
| Actualizar curso inexistente | Recurso no encontrado. |
| Conservar código del curso | Identificador sin cambios. |
| Conservar profesor asignado | Relación sin cambios. |
| Eliminar curso sin inscripciones | Operación exitosa. |
| Eliminar curso con inscripciones | Conflicto. |

### 15.6. Escenarios de inscripciones

| Escenario | Comportamiento esperado |
|---|---|
| Actualizar fecha de inscripción activa | Operación exitosa. |
| Actualizar inscripción cancelada | Conflicto. |
| Actualizar inscripción finalizada | Conflicto. |
| Eliminar inscripción activa sin notas | Operación exitosa. |
| Eliminar inscripción con notas | Conflicto. |
| Eliminar inscripción cancelada | Conflicto. |
| Eliminar inscripción finalizada | Conflicto. |
| Consultar inscripción eliminada | Recurso no encontrado. |

### 15.7. Escenarios de calificaciones

| Escenario | Comportamiento esperado |
|---|---|
| Eliminar calificación existente | Operación exitosa. |
| Eliminar calificación inexistente | Recurso no encontrado. |
| Eliminar nota de inscripción cancelada | Conflicto. |
| Eliminar nota de inscripción finalizada | Conflicto. |
| Consultar calificación eliminada | Recurso no encontrado. |
| Eliminar nota y consultar rendimiento | Rendimiento actualizado. |
| Conservar menos de tres notas | Rendimiento pendiente. |

### 15.8. Validación de campos modificables

| Entidad | Campos |
|---|---|
| Profesor | nombre, edad, profesion, codigo, especialidad |
| Aprendiz | nombre, edad, telefono, correo, direccion |
| Curso | nombre, descripcion, duracion_horas, modalidad |
| Inscripción | fecha_inscripcion |
| Calificación | nota |

La asignación de profesores y las transiciones
de estado utilizan operaciones específicas.

### 15.9. Validación del catálogo de rutas

Las pruebas que verifican la cantidad de rutas
fueron actualizadas de 34 a 43.

| Método | Cantidad |
|---|---:|
| GET | 26 |
| POST | 5 |
| PUT | 5 |
| PATCH | 2 |
| DELETE | 5 |
| Total | 43 |

### 15.10. Estabilización de pruebas HTTP

Durante la ampliación se ajustó la prueba
correspondiente al código HTTP 413.

El servidor puede rechazar una solicitud
por su encabezado Content-Length antes de
recibir completamente el contenido.

La prueba anterior podía producir errores
de escritura cuando el servidor cerraba
anticipadamente la conexión.

La corrección verifica el rechazo mediante
un encabezado que declara un tamaño superior
al máximo permitido.

Commit asociado:

```text
2a9ef5a test: stabilize oversized HTTP request validation
```

La prueba comprueba el rechazo anticipado
por tamaño declarado y no la transmisión
completa de un cuerpo superior al límite.

### 15.11. Ejecución de pruebas REST

```bash
python3 -m unittest discover \
    -s tests/api_rest \
    -t . \
    -v
```

Este comando ejecuta el paquete original
de pruebas REST.

Las pruebas CRUD adicionales también pueden
encontrarse fuera de dicho paquete.

Por este motivo, la validación definitiva
debe utilizar el descubrimiento completo.

### 15.12. Ejecutar sin MySQL

```bash
RUN_MYSQL_TESTS=0 python3 -m unittest discover \
    -s tests \
    -t . \
    -q
```

Las pruebas que requieren integración MySQL
se omiten cuando esta no está habilitada.

### 15.13. Ejecutar la regresión completa

```bash
RUN_MYSQL_TESTS=1 python3 -m unittest discover \
    -s tests \
    -t . \
    -q
```

Resultado registrado:

```text
Ran 723 tests in 38.364s

OK
```

### 15.14. Interpretación de resultados

Las 297 pruebas REST documentadas originalmente
corresponden a la implementación inicial
de la fase 5.

Las 723 pruebas corresponden a la regresión
general posterior a la ampliación CRUD.

No deben interpretarse las 723 pruebas
como pruebas exclusivamente unitarias
o exclusivamente REST.

### 15.15. Conclusión de la actualización

La ampliación incorpora nuevos escenarios
de actualización, eliminación y validación
de restricciones académicas.

La infraestructura reutilizable permite
mantener la separación entre las pruebas
en memoria, las pruebas HTTP y las pruebas
de integración MySQL.