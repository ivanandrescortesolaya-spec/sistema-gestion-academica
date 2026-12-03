# Manual de instalación

## 1. Objetivo y alcance

Preparar localmente la consola, API y persistencia MySQL de la versión integrada. Esta guía describe instalación; los datos de credenciales deben mantenerse privados.

## 2. Requisitos o conceptos previos

Se requiere Git, Python 3.10 o superior (el README registra Python 3.14.4 durante el desarrollo), Docker Engine/Desktop con Compose y acceso al puerto 3307. `requirements.txt` fija `mysql-connector-python==26.10.0` y `python-dotenv==1.2.4`. El esquema declara MySQL 8.4.

## 3. Desarrollo paso a paso

### 3.1 Clonar y preparar Python

```bash
git clone https://github.com/ivanandrescortesolaya-spec/sistema-gestion-academica.git
cd sistema-gestion-academica
git switch develop
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 3.2 Configurar variables privadas

Copiar `infra/.env.example` a `infra/.env` sin sobrescribir una configuración existente. Reemplazar localmente los valores de ejemplo por credenciales privadas. Compose consume `MYSQL_ROOT_PASSWORD`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`; la aplicación consume `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` y `MYSQL_PASSWORD`. Para pruebas, se requieren `DB_TEST_NAME`, `DB_TEST_USER`, `DB_TEST_PASSWORD`. La configuración valida los nombres `sistema_gestion_academica` / `academic_user` y `sistema_gestion_academica_test` / `academic_test_user`, y rechaza `root` como usuario de aplicación.

### 3.3 Iniciar y preparar MySQL

Validar e iniciar el servicio desde la raíz:

```bash
docker compose --env-file infra/.env -f infra/docker-compose.yml config --quiet
docker compose --env-file infra/.env -f infra/docker-compose.yml up -d --wait
docker compose --env-file infra/.env -f infra/docker-compose.yml ps
```

En instalación nueva, seguir este orden de `docs/fase-02/manual-instalacion.md`:

```bash
docker exec -i academic-mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root' < database/init.sql
docker exec -i academic-mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root sistema_gestion_academica' < database/schema.sql
docker exec -i academic-mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root sistema_gestion_academica_test' < database/schema.sql
docker exec -i academic-mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root sistema_gestion_academica' < database/seed.sql
docker exec -i academic-mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root sistema_gestion_academica_test' < database/seed.sql
```

Crear `academic_test_user` con una contraseña privada (la fase 02 describe creación mediante `IDENTIFIED BY RANDOM PASSWORD`), guardar esa contraseña en `DB_TEST_PASSWORD` y luego aplicar los permisos:

```bash
docker exec -i academic-mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root' < database/permissions.sql
```

Comprobar `SHOW TABLES;` y `SELECT * FROM modalidad;` en ambas bases: el esquema define siete tablas y el seed inserta el catálogo. Verificar la conexión de aplicación ejecutando `python main.py` (realiza una comprobación al iniciar); salir con opción `0`.

### 3.4 Iniciar servicios y apagar

```bash
python main_api.py
```

La API escucha por defecto en `http://127.0.0.1:8000/api/v1`. Para detener, interrumpir el proceso con Ctrl+C y conservar el volumen:

```bash
docker compose --env-file infra/.env -f infra/docker-compose.yml stop
```

Para reanudar, usar `start`. No eliminar volúmenes para apagar.

## 4. Ejemplos y evidencias

Las rutas anteriores reproducen la secuencia de fase 02: bases, esquema, catálogo, usuario de pruebas y privilegios. `.env.example` es una plantilla y no contiene credenciales operativas.

## 5. Validación y limitaciones

Si el puerto 3307 está ocupado, ajustar localmente `DB_PORT` y el mapeo Compose coordinadamente. Error 1045 suele indicar credenciales desincronizadas; cambiar `.env` no cambia cuentas de una instancia ya inicializada. Si MySQL no está saludable, revisar `docker compose ... ps` y logs. No ejecutar `docker compose down -v`: puede borrar datos persistentes.

## 6. Referencias internas

[Instalación de fase 02](../fase-02/manual-instalacion.md), [esquema](../../database/schema.sql), [Compose](../../infra/docker-compose.yml), [plantilla de entorno](../../infra/.env.example), [configuración](../../persistencia/configuracion.py), [fábrica](../../persistencia/fabrica.py).
