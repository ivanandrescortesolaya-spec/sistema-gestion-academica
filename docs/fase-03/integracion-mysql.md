# Integración de Python con MySQL

> Esta guía corresponde a la persistencia mediante repositorios de la aplicación anterior. Para Django ORM y la consola por HTTP, consulta la [guía de Django](../../django_api/README.md).

## 1. Introducción

Este documento describe la configuración y ejecución
del Sistema de Gestión Académica con persistencia
relacional mediante MySQL.

## 2. Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| Python | Lenguaje de programación |
| MySQL 8.4 | Sistema gestor de base de datos |
| Docker | Ejecución del servidor MySQL |
| Docker Compose | Administración de infraestructura |
| mysql-connector-python | Conector de Python con MySQL |
| python-dotenv | Carga de variables de entorno |
| unittest | Pruebas automatizadas |
| Git y GitHub | Control de versiones |

## 3. Requisitos previos

- Python instalado.
- Git instalado.
- Docker instalado y operativo.
- Docker Compose disponible.
- Base de datos configurada según la fase 2.
- Credenciales de aplicación y pruebas configuradas.

## 4. Obtener el proyecto

```bash
git clone https://github.com/ivanandrescortesolaya-spec/sistema-gestion-academica.git

cd sistema-gestion-academica

git switch feature/database-persistence
```

Una vez integrada la rama, también podrá utilizarse
la rama que contenga estos cambios.

## 5. Crear el entorno virtual

```bash
python3 -m venv .vend
source .vend/bin/activate
```

## 6. Instalar dependencias

```bash
python3 -m pip install -r requirements.txt
python3 -m pip check
```

Dependencias registradas:

```text
mysql-connector-python==26.10.0
python-dotenv==1.2.4
```

## 7. Configuración del ambiente

El archivo infra/.env contiene la configuración
privada de la infraestructura.

Para una instalación nueva:

```bash
cp infra/.env.example infra/.env
chmod 600 infra/.env
```

No se debe sobrescribir un archivo .env existente.

Las contraseñas deben corresponder a los usuarios
realmente configurados en MySQL.

## 8. Variables de entorno

| Variable | Descripción |
|---|---|
| DB_HOST | Dirección del servidor |
| DB_PORT | Puerto de conexión |
| DB_NAME | Base de datos principal |
| DB_USER | Usuario de aplicación |
| MYSQL_PASSWORD | Contraseña de aplicación |
| DB_TEST_NAME | Base de datos de pruebas |
| DB_TEST_USER | Usuario de pruebas |
| DB_TEST_PASSWORD | Contraseña de pruebas |

Configuración local utilizada:

```text
Host: 127.0.0.1
Puerto: 3307
Base principal: sistema_gestion_academica
Base de pruebas: sistema_gestion_academica_test
Usuario principal: academic_user
Usuario de pruebas: academic_test_user
```

Las contraseñas no se incluyen en la documentación.

## 9. Iniciar MySQL

```bash
docker compose \
    --env-file infra/.env \
    -f infra/docker-compose.yml \
    up -d
```

Verificar el estado:

```bash
docker compose \
    --env-file infra/.env \
    -f infra/docker-compose.yml \
    ps
```

El contenedor debe encontrarse operativo.

En instalaciones nuevas deben ejecutarse los
procedimientos de inicialización, esquema, datos
iniciales y permisos descritos en la documentación
de la fase 2.

## 10. Configuración de Python

ConfiguracionBD carga las variables de entorno
y valida la configuración del ambiente.

La aplicación dispone de dos ambientes:

| Ambiente | Base de datos |
|---|---|
| Aplicación | sistema_gestion_academica |
| Pruebas | sistema_gestion_academica_test |

No se utiliza root como usuario del aplicativo.

## 11. Verificar la conexión

```bash
python3 - <<'PY'
from persistencia import ConfiguracionBD, ConexionMySQL

for pruebas in (False, True):
    config = ConfiguracionBD.desde_entorno(pruebas=pruebas)
    conexion = ConexionMySQL(config)

    print(config.base_datos, conexion.verificar_conexion())
PY
```

Ambas conexiones deben retornar True.

## 12. Ejecutar el aplicativo

```bash
python3 main.py
```

El aplicativo construye el sistema mediante
crear_sistema_mysql().

La fábrica verifica la conexión e inyecta los
repositorios persistentes en GestionAcademica.

## 13. Menú principal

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

## 14. Operaciones persistentes

El sistema permite:

- Registrar y consultar profesores.
- Registrar y consultar aprendices.
- Registrar y consultar cursos.
- Asignar profesores a cursos.
- Registrar inscripciones.
- Cancelar y finalizar inscripciones.
- Registrar y modificar calificaciones.
- Consultar promedios y rendimiento.
- Generar reportes académicos.

## 15. Verificar persistencia

1. Ejecutar el aplicativo.
2. Registrar información de prueba autorizada.
3. Salir del programa.
4. Ejecutar nuevamente el aplicativo.
5. Consultar la información registrada.
6. Comprobar que los datos permanecen almacenados.

Las pruebas automatizadas utilizan una base
independiente de la base principal.

## 16. Ejecutar pruebas originales

```bash
python3 -m unittest discover -s tests -v
```

Las pruebas MySQL se omiten cuando no se habilita
la variable RUN_MYSQL_TESTS.

## 17. Ejecutar todas las pruebas

```bash
RUN_MYSQL_TESTS=1 python3 -m unittest discover -s tests -v
```

Este comando ejecuta las pruebas originales
y las pruebas de integración.

## 18. Solución de problemas

| Problema | Verificación |
|---|---|
| Error de conexión | Revisar el contenedor MySQL. |
| Puerto ocupado | Revisar la configuración del puerto. |
| Acceso denegado | Verificar usuario y contraseña. |
| Base inexistente | Ejecutar la inicialización de fase 2. |
| Módulo no encontrado | Activar el entorno e instalar dependencias. |
| Pruebas omitidas | Habilitar RUN_MYSQL_TESTS=1. |

## 19. Detener MySQL

```bash
docker compose \
    --env-file infra/.env \
    -f infra/docker-compose.yml \
    stop
```

No utilizar down -v si se desea conservar
el volumen de datos.

## 20. Seguridad de la configuración

No deben publicarse:

- Archivos .env.
- Contraseñas.
- Entornos virtuales.
- Copias privadas de bases de datos.
- Información sensible de usuarios.

## 21. Conclusión

La integración permite ejecutar el aplicativo
Python con almacenamiento permanente mediante
MySQL, conservando la lógica académica y la
estructura modular del proyecto.

## 22. Actualización posterior: integración CRUD

La versión ampliada del Sistema de Gestión Académica
permite ejecutar operaciones CRUD sobre MySQL
mediante la consola y la API REST.

### 22.1. Obtener la versión integrada

Para consultar la versión de desarrollo que
incorpora la ampliación CRUD:

```bash
git switch develop
git pull --ff-only origin develop
```

La rama feature/database-persistence corresponde
a la implementación histórica de la fase 3.

### 22.2. Preparar el ambiente

Desde la raíz del repositorio:

```bash
python3 -m venv .vend
source .vend/bin/activate

python3 -m pip install -r requirements.txt
python3 -m pip check
```

El archivo infra/.env debe estar configurado
previamente según el manual de instalación.

En instalaciones nuevas también deben ejecutarse
los procedimientos de inicialización de la
base de datos descritos en la fase 2.

### 22.3. Iniciar la infraestructura

```bash
docker compose \
    --env-file infra/.env \
    -f infra/docker-compose.yml \
    up -d --wait
```

Verificar los servicios:

```bash
docker compose \
    --env-file infra/.env \
    -f infra/docker-compose.yml \
    ps
```

### 22.4. Ejecutar la consola

```bash
python3 main.py
```

La consola utiliza los repositorios MySQL
para almacenar y recuperar información.

### 22.5. Ejecutar la API REST

```bash
python3 main_api.py
```

Dirección local:

```text
http://127.0.0.1:8000/api/v1
```

Verificar el estado del servidor:

```bash
curl -i http://127.0.0.1:8000/api/v1/salud
```

La ruta de salud verifica que el servidor HTTP
responde. No constituye por sí sola una
comprobación completa de la base de datos.

### 22.6. Operaciones disponibles

| Módulo | Operaciones |
|---|---|
| Profesores | Registrar, consultar, actualizar y eliminar. |
| Aprendices | Registrar, consultar, actualizar y eliminar. |
| Cursos | Registrar, consultar, actualizar y eliminar. |
| Inscripciones | Registrar, consultar, actualizar y eliminar. |
| Calificaciones | Registrar, consultar, modificar y eliminar. |

También se conservan las consultas académicas,
asignaciones de profesores, cambios de estado
y generación de reportes.

### 22.7. Verificación funcional del CRUD

Para verificar el funcionamiento de la persistencia:

1. Registrar un profesor de prueba.
2. Consultar el profesor registrado.
3. Actualizar sus datos profesionales.
4. Cerrar el aplicativo.
5. Ejecutar nuevamente el aplicativo.
6. Consultar los datos actualizados.
7. Eliminar el profesor si no tiene cursos asignados.
8. Verificar que el registro ya no se encuentra.

Estas comprobaciones deben realizarse con datos
temporales autorizados.

Las pruebas automatizadas utilizan una base
de datos independiente.

### 22.8. Restricciones de eliminación

El aplicativo impide eliminar registros cuando
la operación incumple las reglas académicas.

El orden de eliminación de registros relacionados,
cuando las reglas de negocio lo permiten, es:

1. Calificaciones.
2. Inscripciones.
3. Cursos.
4. Aprendices.
5. Profesores.

Las inscripciones canceladas o finalizadas no
pueden eliminarse mediante las operaciones
ordinarias del aplicativo.

No deben deshabilitarse las claves foráneas
para forzar eliminaciones.

### 22.9. Ejecutar la regresión completa

```bash
RUN_MYSQL_TESTS=1 python3 -m unittest discover -s tests -t . -q
```

El parámetro -t . establece la raíz del proyecto
como directorio superior de descubrimiento.

Esto permite resolver correctamente los paquetes
y las importaciones de las pruebas.

La regresión posterior a la ampliación CRUD
registró 723 pruebas aprobadas.

### 22.10. Ejecutar pruebas sin MySQL

```bash
RUN_MYSQL_TESTS=0 python3 -m unittest discover -s tests -t . -q
```

Las pruebas que requieren MySQL se omiten
cuando la integración no está habilitada.

### 22.11. Detener los servicios

Para detener el servidor HTTP, utilizar Ctrl+C.

Para detener MySQL:

```bash
docker compose \
    --env-file infra/.env \
    -f infra/docker-compose.yml \
    stop
```

Los datos almacenados en el volumen de MySQL
se conservan.

No utilizar docker compose down -v cuando
se desea conservar la información.

### 22.12. Consideraciones de seguridad

- Mantener las credenciales fuera de Git.
- Utilizar usuarios independientes por ambiente.
- No ejecutar las pruebas sobre la base principal.
- Mantener el servidor HTTP en la interfaz local.
- No exponer públicamente la API sin incorporar
  mecanismos adecuados de autenticación y seguridad.

La aplicación tiene un alcance académico y
no constituye un servicio preparado para
producción pública.