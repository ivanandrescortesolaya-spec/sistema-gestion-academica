
# Manual de instalación y configuración

> Las secciones 1 a 20 documentan la consola original y la API REST sin framework. Para instalar Django y el cliente HTTP, consulta la [sección 21](#21-instalación-de-django-y-su-cliente-http).

## 1. Introducción

El Sistema de Gestión Académica es una aplicación desarrollada en Python que permite administrar profesores, aprendices, cursos, inscripciones, calificaciones y reportes académicos.

El sistema evolucionó desde una aplicación de consola con almacenamiento en memoria hasta una solución integrada con persistencia relacional en MySQL y una API REST desarrollada utilizando la biblioteca estándar de Python.

Este manual describe los procedimientos necesarios para instalar, configurar, ejecutar, verificar y detener correctamente la aplicación.

## 2. Objetivos

- Preparar el entorno de desarrollo y ejecución.
- Instalar las dependencias del proyecto.
- Configurar las variables de entorno.
- Implementar la base de datos MySQL mediante Docker.
- Configurar una base de datos independiente para pruebas.
- Ejecutar la aplicación de consola.
- Iniciar y verificar la API REST.
- Ejecutar las pruebas automatizadas.
- Proteger las credenciales y los datos persistentes.
- Identificar y solucionar errores frecuentes de instalación.

## 3. Requisitos del sistema

### 3.1. Herramientas necesarias

| Herramienta | Versión utilizada en la validación | Propósito |
|---|---|---|
| Python | 3.14.4 | Ejecución de la aplicación |
| Git | Versión compatible instalada | Control de versiones |
| Docker Engine | 29.10.1 | Administración de contenedores |
| Docker Compose | v5.7.1 | Configuración del servicio MySQL |
| MySQL | 8.4 | Persistencia relacional |
| pip | Compatible con Python instalado | Gestión de dependencias |
| Visual Studio Code | Opcional | Edición del código fuente |
| curl | Opcional | Consumo de la API REST |

Las versiones registradas corresponden al entorno utilizado durante la validación integral del 3 de diciembre de 2026.

Se recomienda utilizar Python 3.14.4 para reproducir el entorno validado. La compatibilidad con otras versiones debe comprobarse mediante la suite de pruebas.

### 3.2. Puertos utilizados

| Servicio | Puerto local | Puerto interno |
|---|---:|---:|
| MySQL | 3307 | 3306 |
| API REST | 8000 | No aplica |

MySQL y la API REST se encuentran configurados para acceso local mediante la dirección `127.0.0.1`.

### 3.3. Dependencias de Python

Las dependencias se encuentran declaradas en `requirements.txt`:

```text
mysql-connector-python==26.10.0
python-dotenv==1.2.4
```

La API REST utiliza componentes de la biblioteca estándar de Python, sin depender de frameworks como Flask, Django o FastAPI.

## 4. Obtención del código fuente

### 4.1. Clonar el repositorio

```bash
git clone https://github.com/ivanandrescortesolaya-spec/sistema-gestion-academica.git
```

### 4.2. Ingresar al proyecto

```bash
cd sistema-gestion-academica
```

### 4.3. Seleccionar la rama integrada

Durante el proceso de desarrollo y revisión:

```bash
git switch develop
git pull --ff-only origin develop
```

Una vez aprobada la integración final, la rama `main` contendrá la versión destinada a la entrega.

### 4.4. Verificar el repositorio

```bash
git status
git branch --show-current
git log -5 --oneline
```

## 5. Estructura general del proyecto

```text
sistema-gestion-academica/
├── api/
├── personas/
├── cursos/
├── inscripciones/
├── calificaciones/
├── persistencia/
├── database/
├── infra/
├── tests/
├── docs/
│   ├── fase-01/
│   ├── fase-02/
│   ├── fase-03/
│   ├── fase-04/
│   ├── fase-05/
│   └── fase-06/
├── gestion_academica.py
├── main.py
├── main_api.py
├── requirements.txt
└── README.md
```

| Componente | Responsabilidad |
|---|---|
| `api/` | Infraestructura HTTP y controladores REST |
| `personas/` | Gestión de profesores y aprendices |
| `cursos/` | Gestión de cursos |
| `inscripciones/` | Gestión de inscripciones |
| `calificaciones/` | Gestión de notas y rendimiento |
| `persistencia/` | Configuración, conexión y repositorios MySQL |
| `database/` | Scripts SQL y pruebas de base de datos |
| `infra/` | Configuración de Docker y variables de entorno |
| `tests/` | Pruebas automatizadas |
| `docs/` | Documentación de las seis fases |
| `main.py` | Punto de entrada de la consola |
| `main_api.py` | Punto de entrada de la API REST |

## 6. Configuración del entorno virtual

El entorno virtual permite instalar las dependencias de manera aislada, sin modificar los paquetes globales del sistema operativo.

### 6.1. Linux y macOS

```bash
python3 -m venv .vend
source .vend/bin/activate
```

### 6.2. Windows PowerShell

```powershell
python -m venv .vend
.\.vend\Scripts\Activate.ps1
```

### 6.3. Verificar Python

```bash
python --version
python -m pip --version
```

### 6.4. Instalar dependencias

```bash
python -m pip install -r requirements.txt
```

### 6.5. Validar dependencias

```bash
python -m pip check
```

Resultado esperado:

```text
No broken requirements found.
```

### 6.6. Desactivar el entorno virtual

```bash
deactivate
```

El directorio `.vend/` corresponde a un entorno local y no debe publicarse en el repositorio.

## 7. Configuración de variables de entorno

### 7.1. Crear el archivo privado

Desde la raíz del proyecto, en Linux:

```bash
cp -n infra/.env.example infra/.env
chmod 600 infra/.env
nano infra/.env
```

En Windows PowerShell:

```powershell
if (-not (Test-Path infra/.env)) {
    Copy-Item infra/.env.example infra/.env
}
```

El archivo `.env` debe conservarse dentro del directorio `infra/`.

```text
infra/
├── .env
├── .env.example
└── docker-compose.yml
```

### 7.2. Variables de configuración

| Variable | Descripción |
|---|---|
| `MYSQL_ROOT_PASSWORD` | Contraseña administrativa de MySQL |
| `MYSQL_DATABASE` | Nombre de la base principal |
| `MYSQL_USER` | Usuario de la aplicación |
| `MYSQL_PASSWORD` | Contraseña del usuario de aplicación |
| `MYSQL_TEST_DATABASE` | Nombre de la base de pruebas |
| `DB_HOST` | Dirección del servidor MySQL |
| `DB_PORT` | Puerto local de conexión |
| `DB_NAME` | Base de datos principal |
| `DB_USER` | Usuario de conexión principal |
| `DB_TEST_NAME` | Base de datos de pruebas |
| `DB_TEST_USER` | Usuario exclusivo de pruebas |
| `DB_TEST_PASSWORD` | Contraseña del usuario de pruebas |

### 7.3. Ejemplo de configuración

Los siguientes valores son ilustrativos. Las contraseñas deben reemplazarse por valores privados.

```dotenv
MYSQL_ROOT_PASSWORD=REEMPLAZAR_CONTRASENA_ROOT
MYSQL_DATABASE=sistema_gestion_academica
MYSQL_USER=academic_user
MYSQL_PASSWORD=REEMPLAZAR_CONTRASENA_APLICACION

MYSQL_TEST_DATABASE=sistema_gestion_academica_test

DB_HOST=127.0.0.1
DB_PORT=3307
DB_NAME=sistema_gestion_academica
DB_USER=academic_user

DB_TEST_NAME=sistema_gestion_academica_test
DB_TEST_USER=academic_test_user
DB_TEST_PASSWORD=REEMPLAZAR_CONTRASENA_PRUEBAS
```

La configuración de Python valida los nombres de las bases de datos y usuarios esperados, evitando utilizar el usuario `root` para las operaciones ordinarias de la aplicación.

### 7.4. Protección de credenciales

- No publicar `infra/.env` en GitHub.
- No compartir contraseñas mediante capturas de pantalla.
- No utilizar credenciales administrativas en la aplicación.
- Utilizar contraseñas diferentes para cada usuario.
- Mantener `.env.example` únicamente como plantilla.
- Evitar registrar contraseñas en archivos de evidencias.

Verificar que Git ignora el archivo privado:

```bash
git check-ignore infra/.env
```

## 8. Configuración de MySQL mediante Docker

### 8.1. Verificar Docker

```bash
docker --version
docker compose version
docker info
```

### 8.2. Validar Docker Compose

```bash
docker compose --env-file infra/.env \
    -f infra/docker-compose.yml config --quiet
```

### 8.3. Iniciar el contenedor

```bash
docker compose --env-file infra/.env \
    -f infra/docker-compose.yml up -d --wait
```

### 8.4. Verificar el estado

```bash
docker compose --env-file infra/.env \
    -f infra/docker-compose.yml ps
```

También puede utilizarse:

```bash
docker ps --filter name=academic-mysql
```

Características esperadas:

| Propiedad | Valor |
|---|---|
| Contenedor | `academic-mysql` |
| Imagen | `mysql:8.4` |
| Estado | `healthy` |
| Puerto local | `3307` |
| Puerto interno | `3306` |
| Dirección local | `127.0.0.1` |

### 8.5. Consultar los registros

```bash
docker logs --tail 100 academic-mysql
```

### 8.6. Persistencia de los datos

Docker utiliza un volumen persistente para almacenar la información de MySQL.

La detención del contenedor no implica la eliminación de profesores, aprendices, cursos, inscripciones ni calificaciones.

## 9. Implementación de las bases de datos

Los procedimientos de esta sección corresponden a una instalación nueva.

Si el proyecto ya cuenta con bases de datos configuradas y datos existentes, primero debe verificarse su estado. No se deben volver a ejecutar scripts de inicialización sin revisar sus efectos.

### 9.1. Crear las bases de datos

```bash
docker exec -i academic-mysql \
    sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root' \
    < database/init.sql
```

### 9.2. Implementar el esquema principal

```bash
docker exec -i academic-mysql \
    sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root sistema_gestion_academica' \
    < database/schema.sql
```

### 9.3. Implementar el esquema de pruebas

```bash
docker exec -i academic-mysql \
    sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root sistema_gestion_academica_test' \
    < database/schema.sql
```

### 9.4. Cargar el catálogo principal

```bash
docker exec -i academic-mysql \
    sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root sistema_gestion_academica' \
    < database/seed.sql
```

### 9.5. Cargar el catálogo de pruebas

```bash
docker exec -i academic-mysql \
    sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root sistema_gestion_academica_test' \
    < database/seed.sql
```

### 9.6. Tablas implementadas

| Tabla | Responsabilidad |
|---|---|
| `persona` | Información personal compartida |
| `profesor` | Información profesional |
| `aprendiz` | Información de contacto |
| `modalidad` | Catálogo de modalidades |
| `curso` | Información de cursos |
| `inscripcion` | Relación entre aprendiz y curso |
| `calificacion` | Notas asociadas a inscripciones |

El esquema utiliza siete tablas relacionadas mediante claves primarias, claves foráneas, restricciones de unicidad y validaciones de integridad.

## 10. Configuración del usuario de pruebas

### 10.1. Acceder administrativamente a MySQL

```bash
docker exec -it academic-mysql \
    sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root'
```

### 10.2. Verificar los usuarios existentes

```sql
SELECT User, Host
FROM mysql.user
WHERE User IN ('academic_user', 'academic_test_user');
```

### 10.3. Crear el usuario de pruebas

Únicamente si el usuario no existe, y siguiendo la configuración de cuentas definida en la fase 02:

```sql
CREATE USER 'academic_test_user'@'%'
IDENTIFIED BY RANDOM PASSWORD;
```

MySQL generará una contraseña que deberá almacenarse de manera privada en `DB_TEST_PASSWORD`, dentro de `infra/.env`.

No incluir la contraseña generada en capturas ni archivos de evidencias.

Salir de MySQL:

```sql
EXIT;
```

### 10.4. Aplicar los permisos

```bash
docker exec -i academic-mysql \
    sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root' \
    < database/permissions.sql
```

### 10.5. Verificar los privilegios

Ingresar nuevamente como administrador y ejecutar:

```sql
SHOW GRANTS FOR 'academic_user'@'%';

SHOW GRANTS FOR 'academic_test_user'@'%';
```

El usuario de aplicación debe operar sobre la base principal y el usuario de pruebas sobre la base de pruebas, de acuerdo con los privilegios establecidos en `database/permissions.sql`.

## 11. Verificación de la base de datos

### 11.1. Consultar las bases disponibles

```sql
SHOW DATABASES;
```

Deben encontrarse:

```text
sistema_gestion_academica
sistema_gestion_academica_test
```

### 11.2. Verificar las tablas principales

```sql
USE sistema_gestion_academica;

SHOW TABLES;
```

### 11.3. Verificar las tablas de pruebas

```sql
USE sistema_gestion_academica_test;

SHOW TABLES;
```

### 11.4. Verificar el catálogo de modalidades

```sql
SELECT * FROM modalidad;
```

El catálogo debe contener las modalidades titulada y complementaria.

### 11.5. Verificar la versión de MySQL

```sql
SELECT VERSION();
```

### 11.6. Separación de ambientes

```mermaid
flowchart TD
    A[Aplicacion de consola] --> B[Base principal]
    C[API REST normal] --> B
    D[Pruebas automatizadas] --> E[Base de pruebas]
    B --> F[(sistema_gestion_academica)]
    E --> G[(sistema_gestion_academica_test)]
```

Las pruebas que modifican información deben ejecutarse exclusivamente contra la base de datos de pruebas.

## 12. Ejecución de la aplicación de consola

### 12.1. Activar el entorno virtual

```bash
source .vend/bin/activate
```

### 12.2. Iniciar la aplicación

```bash
python main.py
```

### 12.3. Módulos disponibles

| Opción | Módulo |
|---:|---|
| 1 | Gestión de profesores |
| 2 | Gestión de aprendices |
| 3 | Gestión de cursos |
| 4 | Gestión de inscripciones |
| 5 | Gestión de calificaciones |
| 6 | Reportes académicos |
| 0 | Salir |

La aplicación utiliza la fachada `GestionAcademica` y los repositorios MySQL configurados mediante la fábrica de persistencia.

Para conocer las operaciones de cada módulo, consultar el [manual de usuario](manual-usuario.md).

## 13. Ejecución de la API REST

### 13.1. Iniciar el servidor

```bash
python main_api.py
```

### 13.2. Dirección base

```text
http://127.0.0.1:8000/api/v1
```

### 13.3. Verificar el servicio

Desde una segunda terminal:

```bash
curl -i http://127.0.0.1:8000/api/v1/salud
```

Resultado esperado:

- Código HTTP 200.
- Contenido JSON.
- Indicador `exito` verdadero.
- Estado operativo del servicio.

El endpoint de salud verifica que el servidor responde. Por sí solo no constituye una prueba completa de persistencia MySQL.

### 13.4. Consultar profesores

```bash
curl -i http://127.0.0.1:8000/api/v1/profesores
```

### 13.5. Consultar aprendices

```bash
curl -i http://127.0.0.1:8000/api/v1/aprendices
```

### 13.6. Consultar cursos

```bash
curl -i http://127.0.0.1:8000/api/v1/cursos
```

### 13.7. Consultar inscripciones

```bash
curl -i http://127.0.0.1:8000/api/v1/inscripciones
```

### 13.8. Consultar calificaciones

```bash
curl -i http://127.0.0.1:8000/api/v1/calificaciones
```

### 13.9. Consultar el resumen académico

```bash
curl -i http://127.0.0.1:8000/api/v1/reportes/resumen
```

La API cuenta con 43 endpoints distribuidos entre operaciones CRUD, consultas relacionadas, reportes y verificación de salud.

Para consultar todos los endpoints disponibles, revisar el [manual de la API REST](manual-api-rest.md).

## 14. Validación de la instalación

### 14.1. Verificar dependencias

```bash
python -m pip check
```

### 14.2. Validar la sintaxis

```bash
python -m compileall -q api personas cursos \
    inscripciones calificaciones persistencia \
    tests main.py main_api.py gestion_academica.py
```

### 14.3. Ejecutar pruebas sin integración MySQL

```bash
RUN_MYSQL_TESTS=0 python -m unittest discover -s tests -t . -v
```

Las pruebas que requieren MySQL pueden aparecer como omitidas. Este resultado no equivale a una validación integral.

### 14.4. Ejecutar todas las pruebas con MySQL

```bash
RUN_MYSQL_TESTS=1 python -m unittest discover -s tests -t . -v
```

En Windows PowerShell:

```powershell
$env:RUN_MYSQL_TESTS = "1"
python -m unittest discover -s tests -t . -v
```

### 14.5. Ejecutar las pruebas y conservar evidencia

```bash
set -o pipefail

RUN_MYSQL_TESTS=1 python -m unittest discover -s tests -t . -v \
    2>&1 | tee ~/Desktop/validacion-sistema-academico.txt
```

### 14.6. Resultados de la validación integral

El 3 de diciembre de 2026 se ejecutó la suite completa con MySQL habilitado.

| Indicador | Resultado |
|---|---|
| Rama | `docs/refine-final-documentation` |
| Commit base | `330e596` |
| Python | 3.14.4 |
| Docker | 29.10.1 |
| Docker Compose | v5.7.1 |
| MySQL | 8.4 |
| Estado del contenedor | Healthy |
| Dependencias | Sin dependencias rotas |
| Validación de sintaxis | Sin errores reportados |
| Pruebas totales | 723 |
| Pruebas aprobadas | 723 |
| Pruebas fallidas | 0 |
| Pruebas omitidas | 0 |
| Tiempo de ejecución | 26.409 segundos |
| Código de salida de unittest | 0 |
| Estado Git | Árbol de trabajo limpio |

Salida registrada:

```text
----------------------------------------------------------------------
Ran 723 tests in 26.409s

OK
```

Durante las pruebas de manejo de errores HTTP se generan algunas excepciones simuladas de forma intencional. Estas verifican el comportamiento del servidor ante errores internos, problemas de persistencia y fallos de serialización.

La aparición de dichas excepciones en los registros no implica un fallo de la suite cuando las pruebas correspondientes finalizan correctamente.

Para consultar la evidencia detallada, revisar [resultados de pruebas](resultados-pruebas.md).

## 15. Solución de problemas frecuentes

### 15.1. Python no está instalado

Síntoma:

```text
python: command not found
```

Verificar:

```bash
python3 --version
```

Instalar una versión compatible de Python mediante los mecanismos correspondientes al sistema operativo.

### 15.2. Entorno virtual no activado

Activar nuevamente:

```bash
source .vend/bin/activate
```

### 15.3. Dependencias faltantes

Síntoma:

```text
ModuleNotFoundError
```

Solución:

```bash
python -m pip install -r requirements.txt
python -m pip check
```

### 15.4. Docker no está iniciado

En Linux, cuando Docker se administra mediante systemd:

```bash
sudo systemctl start docker
sudo systemctl status docker
```

### 15.5. Puerto MySQL ocupado

Verificar:

```bash
ss -ltnp | grep ':3307'
```

Si el puerto está ocupado, configurar otro puerto disponible en `DB_PORT`, verificando que Docker Compose utilice el mismo valor.

### 15.6. Puerto de la API ocupado

Verificar:

```bash
ss -ltnp | grep ':8000'
```

Puede iniciarse la API en otro puerto:

```bash
python main_api.py --puerto 8001
```

En ese caso, utilizar el nuevo puerto en las solicitudes HTTP.

### 15.7. Error de autenticación MySQL

El error 1045 puede indicar:

- Contraseña incorrecta.
- Usuario incorrecto.
- Privilegios insuficientes.
- Credenciales desincronizadas con una instancia existente.

Modificar `.env` no cambia automáticamente las contraseñas almacenadas en un volumen MySQL previamente inicializado.

### 15.8. Contenedor MySQL no saludable

Consultar:

```bash
docker ps -a --filter name=academic-mysql

docker logs --tail 100 academic-mysql
```

Verificar configuración, disponibilidad del puerto y estado del servicio antes de modificar o eliminar recursos.

### 15.9. Base de datos o tablas inexistentes

Verificar que se ejecutaron los scripts de instalación:

- `database/init.sql`
- `database/schema.sql`
- `database/seed.sql`
- `database/permissions.sql`

Consultar las bases y tablas existentes antes de repetir la inicialización.

### 15.10. Pruebas MySQL omitidas

Verificar:

- Existencia de `infra/.env`.
- Estado saludable del contenedor.
- Configuración de la base de pruebas.
- Existencia del usuario `academic_test_user`.
- Privilegios correspondientes.
- Activación de `RUN_MYSQL_TESTS=1`.

### 15.11. Error HTTP 409

Indica un conflicto con las reglas de negocio o restricciones de integridad.

Ejemplos:

- Registro duplicado.
- Eliminación de una entidad con relaciones dependientes.
- Modificación de una calificación asociada a una inscripción no activa.

### 15.12. Error HTTP 422

Indica que los datos enviados no cumplen las validaciones requeridas.

Revisar los campos obligatorios, tipos de datos, identificadores y valores permitidos.

## 16. Detención segura del sistema

### 16.1. Detener la consola

Seleccionar la opción:

```text
0. Salir
```

### 16.2. Detener la API REST

Presionar:

```text
Ctrl+C
```

### 16.3. Detener MySQL

```bash
docker compose --env-file infra/.env \
    -f infra/docker-compose.yml stop
```

### 16.4. Reiniciar MySQL

```bash
docker compose --env-file infra/.env \
    -f infra/docker-compose.yml up -d --wait
```

### 16.5. Protección del volumen

No utilizar el siguiente comando como procedimiento ordinario de apagado:

```bash
docker compose down -v
```

La opción `-v` puede eliminar los volúmenes y provocar la pérdida de información persistente.

## 17. Seguridad y buenas prácticas

- Mantener las credenciales fuera del control de versiones.
- Utilizar usuarios MySQL con privilegios limitados.
- Separar la base principal de la base de pruebas.
- Validar las dependencias antes de ejecutar la aplicación.
- Utilizar consultas parametrizadas.
- Conservar los volúmenes persistentes.
- Realizar copias de seguridad antes de cambios destructivos.
- Verificar las reglas de integridad referencial.
- No ejecutar pruebas destructivas sobre la base principal.
- Revisar el estado de Git antes de publicar modificaciones.
- Mantener actualizada la documentación técnica.

La API REST está orientada a un entorno académico y local controlado. Actualmente no incorpora autenticación, autorización ni HTTPS, por lo que no debe exponerse directamente a Internet como servicio de producción.

## 18. Lista de verificación de instalación

### Preparación

- [ ] Git instalado.
- [ ] Python instalado.
- [ ] Docker instalado.
- [ ] Docker Compose disponible.
- [ ] Repositorio clonado.
- [ ] Rama correspondiente seleccionada.

### Configuración

- [ ] Entorno virtual creado.
- [ ] Dependencias instaladas.
- [ ] Archivo `infra/.env` configurado.
- [ ] Credenciales privadas protegidas.
- [ ] Configuración Docker validada.

### Base de datos

- [ ] Contenedor MySQL saludable.
- [ ] Base principal creada.
- [ ] Base de pruebas creada.
- [ ] Siete tablas disponibles en cada base.
- [ ] Catálogo de modalidades disponible.
- [ ] Usuario de aplicación configurado.
- [ ] Usuario de pruebas configurado.
- [ ] Privilegios verificados.

### Ejecución

- [ ] Aplicación de consola operativa.
- [ ] API REST operativa.
- [ ] Endpoint de salud disponible.
- [ ] Consultas académicas disponibles.
- [ ] Dependencias verificadas.
- [ ] Sintaxis validada.
- [ ] Suite completa ejecutada con MySQL.
- [ ] Evidencias conservadas.

Esta lista debe completarse en cada instalación nueva.

## 19. Conclusiones

El procedimiento de instalación permite configurar el Sistema de Gestión Académica mediante un entorno virtual Python y una instancia MySQL administrada con Docker.

La separación entre la base principal y la base de pruebas permite verificar las funcionalidades sin utilizar los registros académicos de la aplicación.

La validación integral realizada el 3 de diciembre de 2026 obtuvo 723 pruebas aprobadas, sin fallos ni omisiones, utilizando MySQL 8.4.

Estos resultados respaldan el funcionamiento del entorno integrado evaluado y complementan las evidencias obtenidas durante las fases anteriores.

La reproducción de la instalación en otros equipos requiere configurar credenciales propias y verificar nuevamente los componentes.

## 20. Referencias internas

### Documentación final

- [README principal](../../README.md)
- [Manual de usuario](manual-usuario.md)
- [Manual técnico](manual-tecnico.md)
- [Arquitectura del sistema](arquitectura-sistema.md)
- [Principios POO y SOLID](principios-poo-solid.md)
- [Manual de la API REST](manual-api-rest.md)
- [Resultados de pruebas](resultados-pruebas.md)
- [Conclusiones](conclusiones.md)

### Documentación de fases anteriores

- [Instalación de la base de datos](../fase-02/manual-instalacion.md)
- [Integración MySQL](../fase-03/integracion-mysql.md)
- [Ejecución de la API](../fase-04/manual-ejecucion-api.md)
- [Estrategia de pruebas](../fase-05/estrategia-pruebas-api.md)

### Archivos de implementación

- [Dependencias](../../requirements.txt)
- [Docker Compose](../../infra/docker-compose.yml)
- [Plantilla de variables de entorno](../../infra/.env.example)
- [Inicialización de bases](../../database/init.sql)
- [Esquema relacional](../../database/schema.sql)
- [Catálogo inicial](../../database/seed.sql)
- [Permisos MySQL](../../database/permissions.sql)
- [Configuración de persistencia](../../persistencia/configuracion.py)
- [Fábrica MySQL](../../persistencia/fabrica.py)
- [Aplicación de consola](../../main.py)
- [Servidor API](../../main_api.py)

## 21. Instalación de Django y su cliente HTTP

Django usa su propio entorno virtual, archivo `.env` y archivo de Compose dentro de `django_api/`. La instancia Django escucha MySQL en `127.0.0.1:3308`. La instancia de la aplicación anterior conserva el puerto `3307`. Sus volúmenes son independientes.

Sigue los [requisitos y comandos de preparación de Django](../../django_api/README.md#ejecutar-en-local). En Django, `manage.py migrate` crea las tablas y carga las modalidades iniciales mediante las migraciones del proyecto. Los scripts de `database/` corresponden a la instalación anterior. Después, ejecuta [Django y el cliente en dos terminales](../../README.md#inicio-de-django-y-de-la-consola-http).

Consulta [migraciones y pruebas](../../django_api/README.md#migraciones-y-pruebas) si necesitas preparar el esquema aislado de pruebas. La [guía de persistencia](../../django_api/README.md#persistencia-del-cliente) indica cómo detener MySQL conservando el volumen.
