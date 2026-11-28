# Estrategia de pruebas de la API REST

## 1. Introducción

La fase 5 del Sistema de Gestión Académica tiene como propósito
verificar el funcionamiento, la integridad, la estabilidad y la
persistencia de la API REST mediante pruebas automatizadas.

La estrategia permite comprobar que la incorporación de la API
no afecta las funcionalidades implementadas durante las fases
anteriores del proyecto.

## 2. Objetivo general

Validar el funcionamiento de la API REST y su integración con
MySQL mediante pruebas unitarias, funcionales, de integración,
concurrencia, persistencia y regresión.

## 3. Objetivos específicos

- Verificar las reglas de negocio del sistema académico.
- Validar las solicitudes y respuestas HTTP.
- Comprobar el funcionamiento de los controladores.
- Verificar el enrutamiento de las solicitudes.
- Validar la serialización de entidades.
- Comprobar el manejo de excepciones.
- Verificar la integración entre Python y MySQL.
- Evaluar operaciones concurrentes.
- Comprobar la persistencia de los registros.
- Detectar regresiones en funcionalidades existentes.
- Garantizar el aislamiento de la base de datos de pruebas.

## 4. Alcance

La estrategia contempla los siguientes módulos:

- Profesores.
- Aprendices.
- Cursos.
- Inscripciones.
- Calificaciones.
- Reportes académicos.
- Enrutador.
- Validaciones.
- Serializadores.
- Respuestas HTTP.
- Excepciones.
- Servidor HTTP.
- Repositorios MySQL.

La API cuenta con 34 rutas registradas bajo el prefijo `/api/v1`.

## 5. Herramientas utilizadas

| Herramienta | Propósito |
|---|---|
| Python 3 | Lenguaje de programación |
| unittest | Automatización de pruebas |
| urllib | Solicitudes HTTP |
| threading | Ejecución del servidor y operaciones concurrentes |
| MySQL 8.4 | Persistencia relacional |
| MySQL Connector/Python | Comunicación con MySQL |
| Docker | Ejecución del motor de base de datos |
| Docker Compose | Administración de infraestructura |
| Git | Control de versiones |
| GitHub | Repositorio remoto |
| Visual Studio Code | Desarrollo y revisión de código |

## 6. Niveles de pruebas

### 6.1. Pruebas unitarias

Evalúan componentes individuales y reglas de negocio sin
depender de una conexión real con MySQL.

Incluyen validaciones, serializadores, excepciones, respuestas
y enrutamiento.

### 6.2. Pruebas funcionales

Comprueban las operaciones de los controladores y las
funcionalidades académicas utilizando gestores en memoria.

### 6.3. Pruebas HTTP

Verifican el comportamiento del servidor mediante solicitudes
HTTP reales realizadas sobre la interfaz local.

Se comprueban códigos de estado, encabezados, contenido JSON,
manejo de errores y continuidad del servicio.

### 6.4. Pruebas de integración

Comprueban la comunicación entre la API, la lógica de negocio,
los repositorios y la base de datos MySQL.

### 6.5. Pruebas de concurrencia

Evalúan el comportamiento del sistema cuando diferentes
solicitudes intentan ejecutar operaciones simultáneamente.

Se verifican registros duplicados, calificaciones, inscripciones
y transiciones de estado.

### 6.6. Pruebas de persistencia

Comprueban que los datos permanecen almacenados después de
reiniciar el servidor HTTP y reconstruir los componentes de
acceso a la base de datos.

### 6.7. Pruebas de regresión

Ejecutan el conjunto completo de pruebas para detectar
afectaciones sobre funcionalidades previamente implementadas.

## 7. Arquitectura de pruebas

```text
Pruebas automatizadas
        |
        v
Servidor HTTP / Enrutador
        |
        v
Controladores REST
        |
        v
GestionAcademica
        |
        +----------------------+
        |                      |
        v                      v
Gestores en memoria      Repositorios MySQL
                               |
                               v
                       Base de datos de pruebas
```

## 8. Aislamiento del entorno

Las pruebas de integración utilizan exclusivamente:

- Base de datos: sistema_gestion_academica_test.
- Usuario: academic_test_user.
- Motor: MySQL 8.4.
- Contenedor: academic-mysql.
- Puerto local: 3307.

La clase BaseIntegracion verifica la identidad de la base de
datos y del usuario antes de ejecutar las pruebas.

Los registros de prueba utilizan identificadores generados
dinámicamente y procedimientos de limpieza.

Las credenciales se administran mediante variables de entorno
y no deben publicarse en el repositorio.

## 9. Distribución de pruebas

| Categoría | Cantidad |
|---|---:|
| Python y lógica de negocio | 182 |
| Integración de repositorios MySQL | 53 |
| Pruebas REST API en memoria y HTTP | 297 |
| Integración API MySQL | 30 |
| Concurrencia API | 10 |
| Persistencia API | 15 |
| Total | 587 |

La fase 5 incorpora 352 pruebas relacionadas con la API REST,
además de conservar las 235 pruebas de las fases anteriores.

## 10. Criterios de aceptación

- Todas las pruebas automatizadas deben aprobarse.
- Las solicitudes válidas deben obtener respuestas correctas.
- Las solicitudes inválidas deben rechazarse.
- Los registros duplicados deben generar conflictos.
- Las calificaciones deben respetar las reglas académicas.
- Las operaciones concurrentes evaluadas deben conservar
  la integridad de los registros.
- Los datos deben conservarse después del reinicio de la API.
- Las pruebas deben utilizar la base de datos de pruebas.
- Los errores internos no deben exponer detalles sensibles
  mediante las respuestas HTTP.
- No deben introducirse regresiones.

## 11. Ejecución general

Desde la raíz del proyecto:

```bash
RUN_MYSQL_TESTS=1 python3 -m unittest discover \
    -s tests \
    -t . \
    -q
```

## 12. Limitaciones

La aprobación de las pruebas no representa una medición de
cobertura de líneas de código.

Las pruebas de concurrencia verifican escenarios definidos,
pero no garantizan la ausencia de interbloqueos bajo cualquier
nivel de carga.

No se realizaron pruebas exhaustivas de rendimiento, seguridad
ofensiva o escalabilidad en producción.

## 13. Conclusión

La estrategia permite verificar los principales componentes
del sistema académico y detectar problemas de integración,
concurrencia y persistencia.

La regresión completa registró 587 pruebas aprobadas sin
fallos, proporcionando evidencia del funcionamiento del
sistema dentro de los escenarios evaluados.

## 14. Actualización posterior: estrategia de pruebas CRUD

La ampliación incorporada mediante el Pull Request #24
completa las operaciones de creación, consulta,
actualización y eliminación de las cinco entidades
principales del Sistema de Gestión Académica.

La estrategia de pruebas se amplía para verificar
las nuevas operaciones y detectar regresiones en
las funcionalidades existentes.

### 14.1. Alcance actualizado

| Indicador | Fase 5 original | Ampliación CRUD |
|---|---:|---:|
| Endpoints REST | 34 | 43 |
| Métodos GET | 26 | 26 |
| Métodos POST | 5 | 5 |
| Métodos PUT | 1 | 5 |
| Métodos PATCH | 2 | 2 |
| Métodos DELETE | 0 | 5 |
| Pruebas automatizadas | 587 | 723 |

Se incorporaron nueve endpoints y 136 pruebas
automatizadas respecto a la línea base anterior.

### 14.2. Objetivos adicionales

- Verificar la actualización de entidades académicas.
- Comprobar la eliminación de registros permitidos.
- Validar las restricciones de integridad referencial.
- Verificar la conservación de identificadores.
- Comprobar las restricciones según el estado de inscripción.
- Verificar la conservación de registros personales compartidos.
- Validar las respuestas HTTP de las nuevas operaciones.
- Comprobar el rendimiento académico después de eliminar notas.
- Verificar las operaciones CRUD mediante la consola.
- Detectar regresiones en las funcionalidades anteriores.

### 14.3. Matriz de operaciones

| Entidad | Crear | Consultar | Actualizar | Eliminar |
|---|---|---|---|---|
| Profesor | Sí | Sí | Sí | Sí |
| Aprendiz | Sí | Sí | Sí | Sí |
| Curso | Sí | Sí | Sí | Sí |
| Inscripción | Sí | Sí | Sí | Sí |
| Calificación | Sí | Sí | Sí | Sí |

La disponibilidad de las operaciones no implica
que todas las eliminaciones estén permitidas.

Cada operación debe respetar las reglas académicas
y las relaciones entre entidades.

### 14.4. Estrategia por niveles

| Nivel | Responsabilidad |
|---|---|
| Dominio | Validación de atributos y comportamientos. |
| Gestores en memoria | Operaciones CRUD sin MySQL. |
| Aplicación | Coordinación de entidades y reglas de negocio. |
| Persistencia | Actualización y eliminación de registros SQL. |
| Controladores REST | Validaciones y respuestas de la API. |
| Servidor HTTP | Procesamiento de solicitudes reales. |
| Consola | Interacción mediante los menús. |
| Regresión | Conservación de funcionalidades existentes. |

### 14.5. Flujo de validación

```mermaid
flowchart TD
    A[Preparar entorno] --> B[Validar sintaxis]
    B --> C[Pruebas de dominio]
    C --> D[Pruebas de gestores]
    D --> E[Pruebas de aplicación]
    E --> F[Pruebas REST]
    F --> G[Integración MySQL]
    G --> H[Pruebas de consola]
    H --> I[Regresión completa]
    I --> J{Resultado satisfactorio}
    J -->|Sí| K[Registrar evidencia]
    J -->|No| L[Corregir errores]
    L --> B
```

### 14.6. Estrategia de actualización

Las pruebas deben verificar:

- Actualizaciones con datos válidos.
- Rechazo de campos inválidos.
- Rechazo de recursos inexistentes.
- Conservación de documentos y códigos inmutables.
- Conservación de relaciones académicas.
- Restricciones de actualización según el estado.
- Unicidad del código profesional.

### 14.7. Estrategia de eliminación

| Entidad | Eliminación permitida cuando |
|---|---|
| Profesor | No tiene cursos asignados. |
| Aprendiz | No tiene inscripciones asociadas. |
| Curso | No tiene inscripciones asociadas. |
| Inscripción | Está activa y no tiene calificaciones. |
| Calificación | Pertenece a una inscripción activa. |

También debe comprobarse que los recursos
eliminados no puedan recuperarse mediante
las operaciones de consulta.

### 14.8. Validación de respuestas HTTP

| Escenario | Código esperado |
|---|---:|
| Creación válida | 201 |
| Consulta válida | 200 |
| Actualización válida | 200 |
| Eliminación válida | 200 |
| Recurso inexistente | 404 |
| Conflicto de integridad | 409 |
| Datos inválidos | 422 |
| Método no permitido | 405 |

Las solicitudes DELETE no deben contener
un cuerpo JSON.

### 14.9. Aislamiento y concurrencia

Se conserva el ambiente independiente de pruebas:

- Base de datos: sistema_gestion_academica_test.
- Usuario: academic_test_user.
- Motor: MySQL 8.4.
- Contenedor: academic-mysql.
- Puerto local: 3307.

Las operaciones persistentes utilizan transacciones
y bloqueos cuando resulta necesario proteger
los registros relacionados.

El mecanismo de reintentos limitados permite
gestionar determinados interbloqueos de MySQL.

Las pruebas de concurrencia existentes forman
parte de la regresión general.

No se afirma que todas las combinaciones
concurrentes de actualización y eliminación
hayan sido verificadas exhaustivamente.

### 14.10. Ejecución de la regresión

Desde la raíz del proyecto:

```bash
source .vend/bin/activate

RUN_MYSQL_TESTS=1 python3 -m unittest discover \
    -s tests \
    -t . \
    -q
```

Resultado registrado después de integrar
la ampliación CRUD:

```text
Ran 723 tests in 38.364s

OK
```

### 14.11. Criterios de aceptación actualizados

- CRUD disponible en los cinco módulos académicos.
- Registro de 43 rutas REST.
- Conservación de las funcionalidades anteriores.
- Cumplimiento de las restricciones de integridad.
- Aislamiento de la base de datos de pruebas.
- Regresión completa sin fallos ni errores reportados.

### 14.12. Limitaciones

La aprobación de las pruebas no representa
una cobertura del 100 % del código fuente.

Tampoco constituye una certificación de seguridad,
rendimiento o escalabilidad en producción.

### 14.13. Conclusión de la actualización

La estrategia ampliada permite verificar las
operaciones CRUD y conservar las validaciones
desarrolladas durante las fases anteriores.

La regresión de 723 pruebas aprobadas proporciona
evidencia del funcionamiento de los escenarios
automatizados evaluados.