# Sistema de Gestión Académica

## Versiones del sistema

El repositorio conserva tres etapas del proyecto académico. Cada una tiene su propio punto de entrada y sus instrucciones de ejecución.

| Etapa | Componentes y documentación |
|---|---|
| Consola original en Python | Menú de [`main.py`](main.py), dominio con POO y SOLID y modos de almacenamiento descritos en el [análisis del aplicativo](docs/fase-01/analisis-aplicativo.md) y el [manual de usuario original](docs/fase-06/manual-usuario.md). |
| API REST sin framework | Servidor [`main_api.py`](main_api.py), controladores en `api/` y repositorios MySQL en `persistencia/`. El [manual REST de la fase 06](docs/fase-06/manual-api-rest.md) documenta sus 43 operaciones. |
| API Django y consola por HTTP | API Django REST Framework, Swagger y cliente [`django_api/cliente_consola.py`](django_api/cliente_consola.py). [Guía de Django](django_api/README.md). |

La consola Django ofrece **59 opciones de menú** para acceder a **48 de 48 operaciones REST**. Incluye formularios, tablas, gestión de profesores, aprendices, cursos, modalidades, inscripciones y calificaciones, así como rendimiento, informes y estado de la API. Los datos se guardan en MySQL y tanto Swagger como la consola usan la misma API.

### Inicio de Django y de la consola HTTP

Prepara el entorno virtual y el archivo local `.env` siguiendo la [instalación de Django](django_api/README.md#ejecutar-en-local). En una terminal, desde la raíz del repositorio, ejecuta:

```bash
cd django_api
docker compose --env-file .env -f infra/docker-compose.yml up -d --wait
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver 127.0.0.1:8000
```

Abre una segunda terminal desde la raíz del repositorio:

```bash
cd django_api
.venv/bin/python cliente_consola.py
```

Con Django en ejecución, abre [Swagger UI](http://127.0.0.1:8000/api/docs/). La base de desarrollo es `academic_django` y el volumen Docker es `academic_django_data`. La [evidencia de la auditoría de Django y de la consola](docs/fase-06/resultados-pruebas.md#23-auditoría-de-django-y-del-cliente-de-consola) registra las 40 pruebas aprobadas y las verificaciones de persistencia e interoperabilidad.

## Referencia histórica de las fases 01 a 06

Los indicadores, comandos y resultados de las secciones siguientes corresponden a la consola original y a la API REST sin framework. La versión con Django se documenta en la guía enlazada arriba.

![Python](https://img.shields.io/badge/Python-3.14.4-blue)
![MySQL](https://img.shields.io/badge/MySQL-8.4-orange)
![Docker](https://img.shields.io/badge/Docker-Compose-blue)
![API](https://img.shields.io/badge/API-REST-green)
![Endpoints](https://img.shields.io/badge/Endpoints-43-blue)
![Tests](https://img.shields.io/badge/Tests-723%20passed-brightgreen)
![CRUD](https://img.shields.io/badge/CRUD-Complete-brightgreen)

## Descripción

Sistema de Gestión Académica desarrollado en Python
mediante Programación Orientada a Objetos (POO),
principios SOLID y arquitectura por capas.

Permite administrar profesores, aprendices, cursos,
inscripciones, calificaciones y reportes académicos
de programas de formación titulada y complementaria.

El sistema dispone de una interfaz de consola,
una API REST y persistencia relacional mediante
MySQL 8.4.

La implementación permite realizar operaciones CRUD
completas sobre las cinco entidades principales,
respetando las reglas académicas y las restricciones
de integridad referencial.

## Estado actual del proyecto

| Indicador | Resultado |
|---|---:|
| Entidades principales con CRUD | 5 |
| Tablas de base de datos | 7 |
| Controladores REST | 6 |
| Endpoints REST | 43 |
| Pruebas automatizadas aprobadas | 723 |
| Fallos reportados en la última regresión | 0 |
| Motor de base de datos | MySQL 8.4 |
| Versión de la API | v1 |

Los resultados corresponden a la validación integral realizada el
3 de diciembre de 2026, después de integrar el Pull Request #26.
Se aprobaron 723 pruebas con MySQL habilitado, sin fallos ni
omisiones, en 26.409 segundos.

## Tabla de contenido

- [Descripción](#descripción)
- [Estado actual del proyecto](#estado-actual-del-proyecto)
- [Objetivo general](#objetivo-general)
- [Tecnologías utilizadas](#tecnologías-utilizadas)
- [Funcionalidades implementadas](#funcionalidades-implementadas)
- [Reglas de negocio](#reglas-de-negocio)
- [Arquitectura del sistema](#arquitectura-del-sistema)
- [Modelo de datos](#modelo-de-datos)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Programación Orientada a Objetos](#programación-orientada-a-objetos)
- [Principios SOLID](#principios-solid)
- [Instalación y configuración](#instalación-y-configuración)
- [Ejecución de la consola](#ejecución-de-la-consola)
- [API REST](#api-rest)
- [Pruebas automatizadas](#pruebas-automatizadas)
- [Documentación del proyecto](#documentación-del-proyecto)
- [Control de versiones](#control-de-versiones)
- [Distribución de responsabilidades](#distribución-de-responsabilidades)
- [Seguridad e integridad](#seguridad-e-integridad)
- [Limitaciones](#limitaciones)
- [Detener los servicios](#detener-los-servicios)
- [Estado de desarrollo](#estado-de-desarrollo)
- [Contexto académico](#contexto-académico)
- [Integrantes](#integrantes)
- [Repositorio](#repositorio)

## Objetivo general

Desarrollar un sistema académico modular que permita
gestionar la formación titulada y complementaria,
aplicando buenas prácticas de programación,
persistencia relacional, servicios REST,
pruebas automatizadas y control de versiones
colaborativo.

## Tecnologías utilizadas

| Tecnología | Propósito |
|---|---|
| Python | Lenguaje principal de programación. |
| MySQL 8.4 | Sistema gestor de base de datos. |
| MySQL Connector/Python | Comunicación entre Python y MySQL. |
| python-dotenv | Administración de variables de entorno. |
| Docker | Contenedorización de la base de datos. |
| Docker Compose | Administración de infraestructura. |
| unittest | Automatización de pruebas. |
| http.server | Implementación del servidor HTTP. |
| urllib | Solicitudes HTTP de pruebas. |
| threading | Ejecución concurrente. |
| Git | Control de versiones. |
| GitHub | Repositorio remoto y colaboración. |
| Visual Studio Code | Desarrollo y revisión de código. |
| Mermaid | Diagramas de arquitectura y relaciones. |

El proyecto fue desarrollado y probado utilizando
Python 3.14.4.

La API REST utiliza componentes de la biblioteca
estándar de Python, sin depender de frameworks
web como Django o Flask.

## Funcionalidades implementadas

### Matriz CRUD

| Módulo | Crear | Consultar | Actualizar | Eliminar |
|---|---|---|---|---|
| Profesores | Sí | Sí | Sí | Sí |
| Aprendices | Sí | Sí | Sí | Sí |
| Cursos | Sí | Sí | Sí | Sí |
| Inscripciones | Sí | Sí | Sí | Sí |
| Calificaciones | Sí | Sí | Sí | Sí |

Las operaciones de eliminación están condicionadas
por las reglas de negocio y la integridad referencial.

### Gestión de profesores

- Registrar profesores.
- Validar nombre, documento, edad, profesión,
  código y especialidad.
- Buscar profesores por documento.
- Buscar profesores por código profesional
  mediante las operaciones de gestión y consola.
- Listar profesores registrados.
- Actualizar información personal y profesional.
- Eliminar profesores sin cursos asignados.
- Consultar cursos asignados.
- Consultar aprendices inscritos en sus cursos.
- Evitar documentos y códigos profesionales duplicados.

### Gestión de aprendices

- Registrar aprendices.
- Validar información personal y de contacto.
- Buscar aprendices por documento.
- Listar aprendices registrados.
- Actualizar información personal.
- Actualizar teléfono, correo y dirección.
- Eliminar aprendices sin inscripciones.
- Consultar cursos e inscripciones.
- Consultar calificaciones y rendimiento académico.

### Gestión de cursos

- Registrar cursos.
- Validar código, nombre, descripción y duración.
- Gestionar las modalidades titulada y complementaria.
- Buscar cursos por código.
- Listar cursos registrados.
- Actualizar información académica.
- Asignar profesores responsables.
- Eliminar cursos sin inscripciones.
- Consultar aprendices inscritos.
- Consultar inscripciones y calificaciones.
- Consultar rendimiento académico.

### Gestión de inscripciones

- Registrar inscripciones de aprendices en cursos.
- Validar la existencia del aprendiz y del curso.
- Evitar inscripciones duplicadas.
- Registrar fecha y estado de inscripción.
- Buscar y listar inscripciones.
- Actualizar fechas de inscripciones activas.
- Cancelar inscripciones.
- Finalizar inscripciones.
- Eliminar inscripciones activas sin calificaciones.
- Consultar calificaciones asociadas.
- Consultar promedio y rendimiento académico.

### Gestión de calificaciones

- Registrar calificaciones.
- Validar notas entre 0.0 y 5.0.
- Validar un máximo de dos decimales en
  las operaciones REST y de persistencia.
- Buscar y listar calificaciones.
- Modificar calificaciones de inscripciones activas.
- Eliminar calificaciones de inscripciones activas.
- Consultar notas por aprendiz, curso o inscripción.
- Calcular promedios académicos.
- Determinar el estado académico.

### Reportes académicos

- Resumen general de entidades registradas.
- Reporte general de calificaciones.
- Consulta de rendimiento por aprendiz.
- Consulta de rendimiento por curso.
- Consulta de rendimiento por inscripción.
- Consulta de promedios y estados académicos.
- Consulta de notas máximas y mínimas.

## Reglas de negocio

### Identificación y unicidad

- El documento identifica de forma única a una persona.
- Una persona puede tener los roles de profesor y aprendiz.
- El código profesional del profesor debe ser único.
- Los códigos de cursos, inscripciones y calificaciones
  deben ser únicos dentro de sus respectivas entidades.
- No se permiten inscripciones duplicadas para una
  misma combinación de aprendiz y curso.

### Estados de inscripción

| Estado | Descripción |
|---|---|
| Activa | Permite las operaciones académicas autorizadas. |
| Cancelada | Inscripción cancelada. |
| Finalizada | Inscripción que terminó su proceso académico. |

Las transiciones de estado se realizan desde
una inscripción activa.

Las inscripciones canceladas o finalizadas
no permiten las operaciones ordinarias de
modificación y eliminación de calificaciones.

### Rendimiento académico

| Condición | Estado |
|---|---|
| Menos de tres calificaciones | Pendiente |
| Promedio igual o superior a 3.0 | Aprobado |
| Promedio inferior a 3.0 | Reprobado |

El promedio se calcula cuando existen al
menos tres calificaciones.

El resultado se presenta con dos decimales.

### Restricciones de actualización

| Entidad | Campos modificables |
|---|---|
| Profesor | Nombre, edad, profesión, código y especialidad. |
| Aprendiz | Nombre, edad, teléfono, correo y dirección. |
| Curso | Nombre, descripción, duración y modalidad. |
| Inscripción | Fecha de inscripción cuando está activa. |
| Calificación | Nota cuando la inscripción está activa. |

La asignación de profesores y los cambios
de estado utilizan operaciones específicas.

Los documentos y los códigos de cursos,
inscripciones y calificaciones permanecen
inmutables mediante las operaciones ordinarias
de actualización.

### Restricciones de eliminación

| Entidad | Condición |
|---|---|
| Profesor | No tener cursos asignados. |
| Aprendiz | No tener inscripciones asociadas. |
| Curso | No tener inscripciones asociadas. |
| Inscripción | Estar activa y no tener calificaciones. |
| Calificación | Pertenecer a una inscripción activa. |

La eliminación de un rol no elimina la persona
cuando todavía existe otro rol asociado.

No se utilizan eliminaciones en cascada
para borrar información académica relacionada.

## Arquitectura del sistema

El proyecto utiliza una arquitectura modular
con separación de responsabilidades.

```mermaid
flowchart TD
    A[Usuario] --> B[Consola main.py]
    C[Cliente HTTP] --> D[API REST]
    D --> E[Enrutador]
    E --> F[Controladores]
    B --> G[GestionAcademica]
    F --> G
    G --> H[Contratos de gestión]
    H --> I[Gestores en memoria]
    H --> J[Repositorios MySQL]
    J --> K[ConexionMySQL]
    K --> L[(MySQL 8.4)]
```

### Capa de dominio

Representa las entidades académicas y sus
comportamientos.

- Persona.
- Profesor.
- Aprendiz.
- Curso.
- Inscripcion.
- Calificacion.

### Capa de aplicación

GestionAcademica coordina los cinco módulos
y aplica las reglas de negocio relacionadas
con las entidades académicas.

### Capa de persistencia

Implementa el almacenamiento y recuperación
de información mediante repositorios MySQL.

Incluye:

- Configuración de conexión.
- Fábrica de dependencias.
- Repositorios por entidad.
- Transacciones.
- Manejo de excepciones.
- Bloqueos de registros.
- Reintentos limitados ante interbloqueos.

### Capa de presentación

Permite interactuar con el sistema mediante:

- Consola interactiva.
- API REST.
- Respuestas JSON.

### Implementaciones alternativas

Los gestores en memoria se conservan como
implementación alternativa para pruebas
y validación de la lógica académica.

La ejecución normal del aplicativo utiliza
la persistencia mediante MySQL.

## Modelo de datos

La base de datos utiliza siete tablas:

| Tabla | Responsabilidad |
|---|---|
| persona | Información personal compartida. |
| profesor | Información profesional. |
| aprendiz | Información de contacto. |
| modalidad | Catálogo de modalidades académicas. |
| curso | Información de cursos. |
| inscripcion | Relación entre aprendices y cursos. |
| calificacion | Notas asociadas a inscripciones. |

### Diagrama entidad-relación

```mermaid
erDiagram
    PERSONA ||--o| PROFESOR : posee
    PERSONA ||--o| APRENDIZ : posee
    MODALIDAD ||--o{ CURSO : clasifica
    PROFESOR o|--o{ CURSO : orienta
    APRENDIZ ||--o{ INSCRIPCION : realiza
    CURSO ||--o{ INSCRIPCION : recibe
    INSCRIPCION ||--o{ CALIFICACION : contiene
```

### Características del modelo

- Claves primarias.
- Claves foráneas.
- Restricciones UNIQUE.
- Restricciones CHECK.
- Integridad referencial.
- Motor InnoDB.
- Normalización hasta tercera forma normal.
- Separación de datos personales y roles.
- Catálogo de modalidades.
- Promedios calculados dinámicamente.

## Estructura del proyecto

La siguiente estructura representa los principales
directorios y archivos del aplicativo.

```text
sistema-gestion-academica/
├── api/
│   ├── controladores/
│   ├── __init__.py
│   ├── enrutador.py
│   ├── excepciones.py
│   ├── respuestas.py
│   ├── rutas.py
│   ├── serializadores.py
│   ├── servidor.py
│   └── validaciones.py
├── personas/
│   ├── personas.py
│   ├── profesores.py
│   ├── aprendices.py
│   ├── gestion_profesores.py
│   └── gestion_aprendices.py
├── cursos/
│   ├── curso.py
│   └── gestion_cursos.py
├── inscripciones/
│   ├── inscripcion.py
│   └── gestion_inscripciones.py
├── calificaciones/
│   ├── calificacion.py
│   └── gestion_calificaciones.py
├── persistencia/
│   ├── repositorios/
│   ├── conexion.py
│   ├── excepciones.py
│   └── fabrica.py
├── database/
│   └── tests/
├── infra/
│   ├── .env.example
│   └── docker-compose.yml
├── tests/
│   ├── api_rest/
│   ├── integracion/
│   └── ...
├── docs/
│   ├── fase-01/
│   ├── fase-02/
│   ├── fase-03/
│   ├── fase-04/
│   ├── fase-05/
│   └── fase-06/
│       ├── arquitectura-sistema.md
│       ├── conclusiones.md
│       ├── manual-api-rest.md
│       ├── manual-instalacion.md
│       ├── manual-tecnico.md
│       ├── manual-usuario.md
│       ├── principios-poo-solid.md
│       └── resultados-pruebas.md
├── gestion_academica.py
├── main.py
├── main_api.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Programación Orientada a Objetos

### Encapsulamiento

Las entidades utilizan atributos privados,
propiedades y setters para controlar el acceso
a la información y validar los datos.

Por ejemplo, Calificacion valida el rango
de las notas y Curso valida la duración
y modalidad académica.

### Abstracción

Persona define un contrato común mediante
métodos abstractos como:

- mostrar_informacion().
- obtener_rol().

Los protocolos de gestión también abstraen
las operaciones utilizadas por GestionAcademica.

### Herencia

Profesor y Aprendiz heredan de Persona,
reutilizando atributos y comportamientos comunes.

### Polimorfismo

Profesor y Aprendiz implementan sus propias
versiones de los métodos abstractos.

Los gestores en memoria y los repositorios
MySQL proporcionan implementaciones alternativas
de los contratos de gestión.

```mermaid
classDiagram
    Persona <|-- Profesor
    Persona <|-- Aprendiz
    Profesor "0..1" -- "0..*" Curso : responsable
    Aprendiz "1" -- "0..*" Inscripcion
    Curso "1" -- "0..*" Inscripcion
    Inscripcion "1" -- "0..*" Calificacion
```

## Principios SOLID

### S — Single Responsibility Principle

Cada componente tiene responsabilidades
específicas.

- Las entidades representan el dominio.
- Los gestores administran operaciones en memoria.
- Los repositorios administran la persistencia.
- GestionAcademica coordina los módulos.
- Los controladores procesan operaciones REST.
- El servidor HTTP administra solicitudes.
- La consola controla la interacción del usuario.

### O — Open/Closed Principle

Los contratos de gestión permiten incorporar
implementaciones alternativas sin modificar
la coordinación académica.

El enrutador permite registrar nuevas rutas
y controladores.

### L — Liskov Substitution Principle

Profesor y Aprendiz respetan el contrato
definido por Persona.

Las implementaciones de los contratos de gestión
buscan mantener comportamientos compatibles
con las operaciones requeridas por la aplicación.

### I — Interface Segregation Principle

Los contratos de gestión se encuentran
separados según las entidades académicas.

- IGestionProfesores.
- IGestionAprendices.
- IGestionCursos.
- IGestionInscripciones.
- IGestionCalificaciones.

Esto evita concentrar todas las operaciones
en una única interfaz general.

### D — Dependency Inversion Principle

GestionAcademica depende de contratos
de gestión y no directamente de implementaciones
concretas.

La fábrica de persistencia configura las
dependencias necesarias para utilizar MySQL.

Ejemplo:

```python
from persistencia.fabrica import crear_sistema_mysql

sistema = crear_sistema_mysql()
```

La misma coordinación académica puede
utilizar gestores en memoria durante
las pruebas correspondientes.

## Instalación y configuración

### Requisitos

- Python 3.14.4 (versión utilizada en la validación).
- Git.
- Docker.
- Docker Compose.
- Acceso a una terminal.
- curl para probar la API REST.

### 1. Clonar el repositorio

```bash
git clone https://github.com/ivanandrescortesolaya-spec/sistema-gestion-academica.git

cd sistema-gestion-academica
```

### 2. Consultar la rama de desarrollo

```bash
git switch develop
git pull --ff-only origin develop
```

### 3. Crear un entorno virtual

```bash
python3 -m venv .vend
```

Activar en Linux:

```bash
source .vend/bin/activate
```

### 4. Instalar dependencias

```bash
python3 -m pip install -r requirements.txt
```

Verificar las dependencias:

```bash
python3 -m pip check
```

### 5. Configurar variables de entorno

Para una instalación nueva:

```bash
cp infra/.env.example infra/.env
chmod 600 infra/.env
```

Editar el archivo:

```bash
nano infra/.env
```

Configurar las contraseñas y variables
correspondientes al ambiente principal
y al ambiente de pruebas.

No sobrescribir un archivo .env existente
si ya contiene una configuración válida.

Las credenciales reales no deben publicarse
en GitHub.

### 6. Iniciar MySQL

```bash
docker compose --env-file infra/.env \
    -f infra/docker-compose.yml up -d --wait
```

Verificar el contenedor:

```bash
docker compose --env-file infra/.env \
    -f infra/docker-compose.yml ps
```

### 7. Configuración de base de datos

| Componente | Valor |
|---|---|
| Contenedor | academic-mysql |
| Motor | MySQL 8.4 |
| Host | 127.0.0.1 |
| Puerto local predeterminado | 3307 |
| Puerto interno | 3306 |
| Base principal | sistema_gestion_academica |
| Usuario principal | academic_user |
| Base de pruebas | sistema_gestion_academica_test |
| Usuario de pruebas | academic_test_user |

En instalaciones nuevas, completar la
inicialización del esquema, datos de catálogo,
usuarios y permisos según la documentación
de la fase 2.

Consultar:

[Manual de instalación final](docs/fase-06/manual-instalacion.md) y
[documentación de implementación de base de datos](docs/fase-02/)

El aplicativo requiere que ambas bases de
datos estén correctamente inicializadas
para ejecutar la regresión completa.

## Ejecución de la consola

Desde la raíz del proyecto:

```bash
source .vend/bin/activate
python3 main.py
```

### Menú principal

```text
====================================
   SISTEMA DE GESTIÓN ACADÉMICA
====================================
1. Gestión de profesores
2. Gestión de aprendices
3. Gestión de cursos
4. Gestión de inscripciones
5. Gestión de calificaciones
6. Reportes académicos
0. Salir
```

### Flujo de uso sugerido

1. Registrar un profesor.
2. Registrar un aprendiz.
3. Registrar un curso.
4. Asignar el profesor al curso.
5. Inscribir al aprendiz.
6. Registrar al menos tres calificaciones.
7. Consultar el promedio y estado académico.
8. Actualizar los registros permitidos.
9. Consultar los reportes académicos.

Los datos se conservan en MySQL después
de cerrar el aplicativo.

## API REST

### Iniciar el servidor

```bash
python3 main_api.py
```

URL base:

```text
http://127.0.0.1:8000/api/v1
```

### Iniciar en ambiente de pruebas

```bash
python3 main_api.py --pruebas
```

### Utilizar otro puerto

```bash
python3 main_api.py --puerto 8080
```

### Verificar disponibilidad

```bash
curl -i http://127.0.0.1:8000/api/v1/salud
```

La ruta de salud permite comprobar que
el servidor HTTP responde.

No constituye por sí sola una comprobación
completa de la conexión con MySQL.

### Distribución de endpoints

| Módulo | GET | POST | PUT | PATCH | DELETE | Total |
|---|---:|---:|---:|---:|---:|---:|
| Salud | 1 | 0 | 0 | 0 | 0 | 1 |
| Profesores | 4 | 1 | 1 | 0 | 1 | 7 |
| Aprendices | 6 | 1 | 1 | 0 | 1 | 9 |
| Cursos | 6 | 1 | 2 | 0 | 1 | 10 |
| Inscripciones | 5 | 1 | 1 | 1 | 1 | 9 |
| Calificaciones | 2 | 1 | 0 | 1 | 1 | 5 |
| Reportes | 2 | 0 | 0 | 0 | 0 | 2 |
| Total | 26 | 5 | 5 | 2 | 5 | 43 |

### Endpoints de salud

| Método | Ruta |
|---|---|
| GET | /salud |

### Endpoints de profesores

| Método | Ruta |
|---|---|
| GET | /profesores |
| POST | /profesores |
| GET | /profesores/{documento} |
| PUT | /profesores/{documento} |
| DELETE | /profesores/{documento} |
| GET | /profesores/{documento}/cursos |
| GET | /profesores/{documento}/aprendices |

### Endpoints de aprendices

| Método | Ruta |
|---|---|
| GET | /aprendices |
| POST | /aprendices |
| GET | /aprendices/{documento} |
| PUT | /aprendices/{documento} |
| DELETE | /aprendices/{documento} |
| GET | /aprendices/{documento}/cursos |
| GET | /aprendices/{documento}/inscripciones |
| GET | /aprendices/{documento}/calificaciones |
| GET | /aprendices/{documento}/rendimiento |

### Endpoints de cursos

| Método | Ruta |
|---|---|
| GET | /cursos |
| POST | /cursos |
| GET | /cursos/{codigo} |
| PUT | /cursos/{codigo} |
| DELETE | /cursos/{codigo} |
| PUT | /cursos/{codigo}/profesor |
| GET | /cursos/{codigo}/aprendices |
| GET | /cursos/{codigo}/inscripciones |
| GET | /cursos/{codigo}/calificaciones |
| GET | /cursos/{codigo}/rendimiento |

### Endpoints de inscripciones

| Método | Ruta |
|---|---|
| GET | /inscripciones |
| POST | /inscripciones |
| GET | /inscripciones/{codigo} |
| PUT | /inscripciones/{codigo} |
| DELETE | /inscripciones/{codigo} |
| PATCH | /inscripciones/{codigo}/estado |
| GET | /inscripciones/{codigo}/calificaciones |
| GET | /inscripciones/{codigo}/rendimiento |
| GET | /inscripciones/{codigo}/promedio |

### Endpoints de calificaciones

| Método | Ruta |
|---|---|
| GET | /calificaciones |
| POST | /calificaciones |
| GET | /calificaciones/{codigo} |
| PATCH | /calificaciones/{codigo} |
| DELETE | /calificaciones/{codigo} |

### Endpoints de reportes

| Método | Ruta |
|---|---|
| GET | /reportes/resumen |
| GET | /reportes/calificaciones |

Todas las rutas utilizan el prefijo /api/v1.

### Ejemplo de operaciones CRUD

Los siguientes ejemplos deben ejecutarse
en un ambiente de pruebas y con identificadores
temporales que no estén registrados.

Configurar la URL:

```bash
BASE_URL="http://127.0.0.1:8000/api/v1"
```

#### Crear profesor

```bash
curl -i -X POST "$BASE_URL/profesores" \
    -H "Content-Type: application/json" \
    -d '{
        "nombre": "Profesor Demo",
        "documento": 1000000001,
        "edad": 35,
        "profesion": "Ingeniero de sistemas",
        "codigo": 1001,
        "especialidad": "Python"
    }'
```

Resultado esperado: HTTP 201.

#### Consultar profesor

```bash
curl -i "$BASE_URL/profesores/1000000001"
```

Resultado esperado: HTTP 200.

#### Actualizar profesor

```bash
curl -i -X PUT "$BASE_URL/profesores/1000000001" \
    -H "Content-Type: application/json" \
    -d '{
        "nombre": "Profesor Demo Actualizado",
        "edad": 36,
        "profesion": "Ingeniero de sistemas",
        "codigo": 1001,
        "especialidad": "Python y MySQL"
    }'
```

Resultado esperado: HTTP 200.

#### Eliminar profesor

```bash
curl -i -X DELETE \
    "$BASE_URL/profesores/1000000001"
```

Resultado esperado: HTTP 200 si el profesor
no tiene cursos asignados.

#### Verificar eliminación

```bash
curl -i "$BASE_URL/profesores/1000000001"
```

Resultado esperado: HTTP 404.

### Estructura de respuestas

Ejemplo ilustrativo de respuesta exitosa:

```json
{
    "exito": true,
    "mensaje": "Operación exitosa",
    "datos": {}
}
```

Ejemplo ilustrativo de respuesta de error:

```json
{
    "exito": false,
    "mensaje": "Recurso no encontrado",
    "datos": null
}
```

### Códigos HTTP

| Código | Significado |
|---:|---|
| 200 | Operación exitosa. |
| 201 | Recurso creado. |
| 400 | Solicitud incorrecta. |
| 404 | Recurso no encontrado. |
| 405 | Método no permitido. |
| 408 | Tiempo de espera agotado. |
| 409 | Conflicto de integridad o regla de negocio. |
| 413 | Contenido demasiado grande. |
| 415 | Formato no soportado. |
| 422 | Datos inválidos. |
| 500 | Error interno. |
| 503 | Servicio no disponible. |

Documentación detallada:

- [Arquitectura de la API](docs/fase-04/arquitectura-api.md)
- [Documentación de endpoints](docs/fase-04/endpoints-api.md)
- [Manual de ejecución de la API](docs/fase-04/manual-ejecucion-api.md)
- [Evidencias de la API](docs/fase-04/evidencias-api.md)

## Pruebas automatizadas

El proyecto utiliza unittest para verificar:

- Entidades del dominio.
- Gestores en memoria.
- Gestión académica.
- Menús de consola.
- Repositorios MySQL.
- Controladores REST.
- Validaciones.
- Serializadores.
- Enrutamiento.
- Respuestas HTTP.
- Manejo de excepciones.
- Concurrencia.
- Persistencia.
- Operaciones CRUD.
- Regresión general.

### Validación de sintaxis

```bash
python3 -m compileall -q \
    api personas cursos inscripciones \
    calificaciones persistencia tests \
    main.py main_api.py gestion_academica.py
```

### Ejecutar todas las pruebas

```bash
RUN_MYSQL_TESTS=1 python3 -m unittest discover \
    -s tests \
    -t . \
    -v
```

### Ejecutar en modo resumido

```bash
RUN_MYSQL_TESTS=1 python3 -m unittest discover \
    -s tests \
    -t . \
    -q
```

### Ejecutar sin integración MySQL

```bash
RUN_MYSQL_TESTS=0 python3 -m unittest discover \
    -s tests \
    -t . \
    -q
```

Las pruebas que requieren MySQL se omiten
cuando la integración no está habilitada.

### Ejecutar pruebas REST

```bash
python3 -m unittest discover \
    -s tests/api_rest \
    -t . \
    -v
```

### Ejecutar pruebas de integración

```bash
RUN_MYSQL_TESTS=1 python3 -m unittest discover \
    -s tests/integracion \
    -t . \
    -v
```

### Ejecutar pruebas de concurrencia

```bash
RUN_MYSQL_TESTS=1 python3 -m unittest \
    tests.integracion.test_api_concurrencia \
    -v
```

### Ejecutar pruebas de persistencia

```bash
RUN_MYSQL_TESTS=1 python3 -m unittest \
    tests.integracion.test_api_persistencia \
    -v
```

### Ejecutar pruebas de base de datos

```bash
./database/tests/test_permissions.sh
./database/tests/run_tests.sh
./database/tests/test_persistence.sh
```

Estas comprobaciones SQL se contabilizan
de forma independiente de las pruebas unittest.

### Evolución de las pruebas

| Etapa | Pruebas aprobadas |
|---|---:|
| Aplicativo original | 182 |
| Persistencia MySQL | 235 |
| Implementación REST | 235 |
| Pruebas REST completas | 587 |
| CRUD profesores | 677 |
| CRUD aprendices | 690 |
| CRUD cursos | 701 |
| CRUD inscripciones | 712 |
| CRUD calificaciones | 723 |

```mermaid
xychart-beta
    title "Evolución de pruebas automatizadas"
    x-axis ["Original", "MySQL", "Fase 5", "CRUD"]
    y-axis "Pruebas" 0 --> 800
    bar [182, 235, 587, 723]
```

### Último resultado confirmado

Validación integral del 3 de diciembre de 2026, sobre el commit base
`330e596`, en la rama `docs/refine-final-documentation`.

```text
----------------------------------------------------------------------
Ran 723 tests in 26.409s

OK
```

| Indicador | Resultado |
|---|---:|
| Pruebas ejecutadas | 723 |
| Pruebas aprobadas | 723 |
| Fallos | 0 |
| Errores de ejecución | 0 |
| Pruebas omitidas | 0 |
| Porcentaje de aprobación | 100 % |
| Tiempo de ejecución | 26.409 segundos |
| Código de salida | 0 |
| Integración MySQL | Habilitada |
| Estado del contenedor MySQL | Healthy |

### Comparación de resultados

| Validación | Pruebas aprobadas | Omitidas | Tiempo |
|---|---:|---:|---:|
| Regresión posterior al PR #24 | 723 | 0 | 38.364 s |
| Validación documental del 30/11/2026 | 571 | 152 | 2.230 s |
| Validación integral del 03/12/2026 | 723 | 0 | 26.409 s |

La última ejecución incluyó las pruebas de integración MySQL omitidas
anteriormente. El porcentaje de aprobación no representa cobertura total
del código fuente. Los tiempos pueden variar según los recursos disponibles.

Consultar los [resultados finales de pruebas](docs/fase-06/resultados-pruebas.md).

### Aislamiento de pruebas

Las pruebas de integración utilizan:

- Base de datos: sistema_gestion_academica_test.
- Usuario: academic_test_user.

La configuración verifica la identidad
del ambiente antes de realizar operaciones.

Las pruebas no deben ejecutarse sobre
la base de datos principal.

## Documentación del proyecto

El desarrollo se organiza en seis fases.

| Fase | Descripción | Estado |
|---|---|---|
| 01 | Diseño de base de datos | Completada |
| 02 | Implementación de base de datos | Completada |
| 03 | Persistencia mediante MySQL | Completada |
| 04 | Implementación de API REST | Completada |
| 05 | Pruebas automatizadas REST | Completada |
| 06 | Documentación final | Completada, pendiente de integración final |

### Fase 01 — Diseño de base de datos

- Análisis del aplicativo.
- Reglas de negocio.
- Diccionario de datos.
- Modelo entidad-relación.
- Modelo relacional.
- Normalización.
- Selección del SGBD.

[Consultar documentación](docs/fase-01/)

### Fase 02 — Implementación de base de datos

- Infraestructura Docker.
- Creación del esquema relacional.
- Restricciones de integridad.
- Usuarios y permisos.
- Validación SQL.
- Persistencia de información.

[Consultar documentación](docs/fase-02/)

### Fase 03 — Persistencia MySQL

- [Arquitectura de persistencia](docs/fase-03/arquitectura-persistencia.md)
- [Integración MySQL](docs/fase-03/integracion-mysql.md)
- [Pruebas de integración](docs/fase-03/pruebas-integracion.md)
- [Evidencias de pruebas](docs/fase-03/evidencias-pruebas.md)

### Fase 04 — API REST

- [Arquitectura de la API](docs/fase-04/arquitectura-api.md)
- [Endpoints de la API](docs/fase-04/endpoints-api.md)
- [Manual de ejecución](docs/fase-04/manual-ejecucion-api.md)
- [Evidencias de la API](docs/fase-04/evidencias-api.md)

### Fase 05 — Pruebas de API REST

- [Estrategia de pruebas](docs/fase-05/estrategia-pruebas-api.md)
- [Pruebas unitarias y funcionales](docs/fase-05/pruebas-unitarias-api.md)
- [Pruebas de integración](docs/fase-05/pruebas-integracion-api.md)
- [Evidencias de pruebas](docs/fase-05/evidencias-pruebas-api.md)

### Fase 06 — Documentación final

Consolida la documentación técnica, funcional y académica del sistema.

| Documento | Descripción |
|---|---|
| [Manual de instalación](docs/fase-06/manual-instalacion.md) | Configuración y ejecución |
| [Manual de usuario](docs/fase-06/manual-usuario.md) | Utilización de los módulos académicos |
| [Manual técnico](docs/fase-06/manual-tecnico.md) | Componentes, contratos y mantenimiento |
| [Arquitectura del sistema](docs/fase-06/arquitectura-sistema.md) | Diseño modular y diagramas |
| [Principios POO y SOLID](docs/fase-06/principios-poo-solid.md) | Principios de diseño |
| [Manual API REST](docs/fase-06/manual-api-rest.md) | Documentación de los 43 endpoints |
| [Resultados de pruebas](docs/fase-06/resultados-pruebas.md) | Evidencias de validación integral |
| [Conclusiones](docs/fase-06/conclusiones.md) | Resultados y aprendizajes |

#### Validación final

- 723 pruebas automatizadas aprobadas, sin fallos ni omisiones.
- MySQL 8.4 operativo durante la validación.
- 43 endpoints REST registrados.
- CRUD completo de las cinco entidades académicas.
- Documentación consolidada de las seis fases.

La documentación inicial fue integrada mediante el Pull Request #26 y
posteriormente refinada para incorporar la validación integral con MySQL.

[Consultar documentación completa de la fase 06](docs/fase-06/)

## Control de versiones

El proyecto utiliza Git y GitHub con un
flujo de desarrollo colaborativo.

### Ramas principales

| Rama | Responsabilidad |
|---|---|
| main | Versión principal del proyecto. |
| develop | Integración de funcionalidades. |
| feature/* | Desarrollo de funcionalidades. |
| fix/* | Corrección de errores. |
| docs/* | Actualización de documentación. |

### Convención de commits

Los commits utilizan mensajes descriptivos
en inglés siguiendo convenciones como:

```text
feat: implement academic functionality
fix: resolve persistence error
test: verify CRUD operations
docs: update project documentation
refactor: improve application architecture
style: remove trailing whitespace
```

### Flujo de integración

```mermaid
flowchart LR
    A[Feature / Fix / Docs] --> B[Pull Request]
    B --> C[Revisión y pruebas]
    C --> D[develop]
    D --> E[Pull Request final]
    E --> F[main]
```

La ampliación CRUD fue integrada mediante
el Pull Request #24.

| Indicador | Resultado |
|---|---:|
| Commits de ampliación | 24 |
| Archivos modificados | 35 |
| Líneas agregadas | 4037 |
| Líneas eliminadas | 23 |
| Nuevos endpoints | 9 |
| Nuevas pruebas | 136 |

## Distribución de responsabilidades

### Integrante 1 — Ivan Andrés Cortés Olaya

- Clase abstracta Persona.
- Gestión de profesores.
- Gestión de aprendices.
- Gestión de cursos.
- Gestión académica centralizada.
- Menú interactivo.
- Integración de módulos.
- Arquitectura y principios SOLID.
- Persistencia mediante MySQL.
- Implementación y pruebas de la API REST.
- Ampliación CRUD.
- Actualización documental de las fases 1 a 5.
- Validación integral de las 723 pruebas automatizadas.
- Revisión y refinamiento de la documentación final.
- Consolidación de evidencias de la fase 06.

### Integrante 2 — Jorge Steven Gutiérrez Fierro

- Gestión de inscripciones.
- Gestión de calificaciones.
- Consultas académicas correspondientes.
- Reportes de calificaciones.
- Elaboración inicial de los ocho documentos de la fase 06.

### Trabajo colaborativo

La documentación final consolida las contribuciones de ambos integrantes
y las evidencias obtenidas durante las seis fases del desarrollo.

## Seguridad e integridad

El proyecto incorpora:

- Validación de datos de entrada.
- Consultas SQL parametrizadas.
- Restricciones de integridad referencial.
- Transacciones MySQL.
- Manejo controlado de excepciones.
- Separación de usuarios de base de datos.
- Ambiente independiente de pruebas.
- Variables de entorno para credenciales.
- Reintentos limitados ante interbloqueos.
- Límite de contenido HTTP de 1 MiB.
- Ejecución local del servidor HTTP.

Las credenciales no deben incluirse en
archivos publicados en GitHub.

## Limitaciones

El sistema tiene un alcance académico.

Actualmente no incorpora:

- Autenticación de usuarios.
- Autorización mediante roles de acceso.
- Interfaz gráfica o frontend web.
- HTTPS.
- Paginación de resultados.
- Limitación de solicitudes por cliente.
- Pool de conexiones MySQL.
- Auditoría completa de operaciones.
- Certificación de seguridad o rendimiento.

Los gestores en memoria y los repositorios
MySQL pueden presentar diferencias en
determinadas validaciones y reglas de redondeo.

La aprobación de las pruebas no garantiza
la ausencia absoluta de errores ni de
condiciones de carrera.

No se recomienda exponer directamente
el servidor HTTP a Internet.

## Detener los servicios

Para detener la consola o el servidor HTTP,
utilizar la opción de salida correspondiente
o Ctrl+C.

Para detener MySQL:

```bash
docker compose --env-file infra/.env \
    -f infra/docker-compose.yml stop
```

Para iniciar nuevamente:

```bash
docker compose --env-file infra/.env \
    -f infra/docker-compose.yml up -d --wait
```

La información almacenada se conserva
en el volumen de MySQL.

No utilizar docker compose down -v si
se desea conservar los datos.

## Estado de desarrollo

- [x] Gestión de profesores.
- [x] Gestión de aprendices.
- [x] Gestión de cursos.
- [x] Gestión de inscripciones.
- [x] Gestión de calificaciones.
- [x] Gestión académica centralizada.
- [x] Reportes académicos.
- [x] Menú interactivo.
- [x] Cuatro pilares de POO.
- [x] Aplicación de principios SOLID.
- [x] Diseño de base de datos.
- [x] Implementación de MySQL.
- [x] Infraestructura Docker.
- [x] Persistencia mediante repositorios.
- [x] API REST.
- [x] 43 endpoints registrados.
- [x] CRUD completo de las cinco entidades.
- [x] Pruebas de integración.
- [x] Pruebas de concurrencia.
- [x] Pruebas de persistencia.
- [x] 723 pruebas automatizadas aprobadas.
- [x] Actualización documental de las fases 1 a 5.
- [x] Elaboración de la documentación de la fase 06.
- [x] Revisión y refinamiento de los manuales finales.
- [x] Consolidación de evidencias finales.
- [x] Validación integral con MySQL habilitado.
- [x] Aprobación e integración de las mejoras documentales.
- [x] Integración final de develop hacia main.

## Contexto académico

- Institución: Servicio Nacional de Aprendizaje (SENA).
- Programa: Análisis y Desarrollo de Software (ADSO).
- Tipo de proyecto: Actividad académica colaborativa.
- Lenguaje principal: Python.
- Base de datos: MySQL.
- Metodología: Programación Orientada a Objetos,
  principios SOLID y desarrollo colaborativo.



## Integrantes

- Ivan Andrés Cortés Olaya.
- Jorge Steven Gutiérrez Fierro.

## Repositorio

[Sistema de Gestión Académica en GitHub](https://github.com/ivanandrescortesolaya-spec/sistema-gestion-academica)

---

Proyecto académico desarrollado como parte
del proceso de formación en desarrollo de software.
