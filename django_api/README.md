# API Django del Sistema de Gestión Académica

La aplicación `academico` implementa el [MER del proyecto](../docs/fase-01/modelo-entidad-relacion.md) con Django ORM y MySQL 8.4. Los serializadores de Django REST Framework validan las solicitudes. Las vistas coordinan las transacciones y los servicios reutilizan las reglas de roles, inscripciones y rendimiento.

## Ejecutar en local

Desde `django_api/`, instala las dependencias en el entorno virtual que uses para este proyecto y conserva tu archivo `.env` si ya existe. En una instalación nueva, copia `.env.example` a `.env` y completa las credenciales. Si `mysqlclient` se compila desde fuentes, el sistema debe tener el compilador, las cabeceras de Python y los paquetes de desarrollo de MySQL y `pkg-config`.

```bash
.venv/bin/python -m pip install -r requirements.txt
docker compose --env-file .env -f infra/docker-compose.yml ps
```

El contenedor `academic-django-mysql` expone MySQL en `127.0.0.1:3308` y guarda sus datos en `academic_django_data`. El esquema de Django es `academic_django`. La instancia anterior usa el puerto `3307` y su propio volumen. En una instalación nueva, inicia el servicio con `docker compose --env-file .env -f infra/docker-compose.yml up -d`.

```bash
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver 127.0.0.1:8000
```

Swagger está en [`/api/docs/`](http://127.0.0.1:8000/api/docs/) y el esquema OpenAPI en [`/api/schema/`](http://127.0.0.1:8000/api/schema/). En el servidor local, `DJANGO_DEBUG=True` habilita la entrega de los archivos estáticos de Swagger.

## Rutas

Todas las rutas de la tabla empiezan por `/api/v1`. El documento y los códigos son identificadores de negocio. En las solicitudes, envía el documento como cadena decimal para preservar todos sus dígitos. También se acepta un entero JSON. Las respuestas contienen `exito`, `mensaje` y `datos`. El alta devuelve `201` y una cabecera `Location`. La eliminación devuelve `200` con `datos: null`.

| Método | Ruta | Operación |
| --- | --- | --- |
| GET | `/salud` | Estado de la API |
| GET, POST | `/profesores`, `/aprendices` | Listar o crear roles |
| GET, PUT, DELETE | `/profesores/{documento}`, `/aprendices/{documento}` | Consultar, actualizar o eliminar un rol |
| GET | `/profesores/{documento}/cursos`, `/profesores/{documento}/aprendices` | Cursos a cargo y aprendices agrupados por curso |
| GET | `/aprendices/{documento}/{cursos,inscripciones,calificaciones,rendimiento}` | Consultas del aprendiz |
| GET, POST | `/modalidades` | Listar o crear modalidades |
| GET, PUT, DELETE | `/modalidades/{id}` | Consultar, actualizar o eliminar una modalidad |
| GET, POST | `/cursos` | Listar o crear cursos |
| GET, PUT, DELETE | `/cursos/{codigo}` | Consultar, actualizar o eliminar un curso |
| PUT | `/cursos/{codigo}/profesor` | Asignar o reemplazar el profesor mediante su `documento` |
| GET | `/cursos/{codigo}/{aprendices,inscripciones,calificaciones,rendimiento}` | Consultas del curso |
| GET, POST | `/inscripciones` | Listar o crear inscripciones |
| GET, PUT, DELETE | `/inscripciones/{codigo}` | Consultar, actualizar la fecha o eliminar una inscripción |
| PATCH | `/inscripciones/{codigo}/estado` | Cambiar a `Cancelada` o `Finalizada` |
| GET | `/inscripciones/{codigo}/{calificaciones,rendimiento,promedio}` | Consultar notas, rendimiento o promedio |
| GET, POST | `/calificaciones` | Listar o registrar calificaciones |
| GET, PATCH, DELETE | `/calificaciones/{codigo}` | Consultar, modificar la nota o eliminar una calificación |
| GET | `/reportes/resumen`, `/reportes/calificaciones` | Conteo de entidades y reporte de notas con promedio, extremos y detalle |

El alta de una inscripción recibe `codigo`, `documento_aprendiz` y `codigo_curso`. El alta de una calificación recibe `codigo`, `codigo_inscripcion` y `nota` como número de 0 a 5 con hasta dos decimales. Ambas altas admiten una fecha ISO opcional. Su valor predeterminado es la fecha de Bogotá.

Una inscripción nueva queda `Activa`. Solo en ese estado se puede cambiar su fecha, eliminarla si carece de calificaciones y registrar, modificar o eliminar sus notas. Con menos de tres notas, el rendimiento es `Pendiente` y la ruta de promedio devuelve `422`. A partir de tres notas se calcula la media aritmética con redondeo decimal a dos posiciones. Se aprueba desde `3.00`.

La API devuelve `400` para JSON mal formado, `404` para recursos inexistentes, `409` para duplicados, dependencias y conflictos de estado, y `422` para datos inválidos. Las respuestas de validación incluyen el campo `errores`.

## Migraciones y pruebas

`0001_initial` crea las siete tablas académicas y sus restricciones. `0002_modalidades_iniciales` registra `titulada` y `complementaria`. Persona comparte nombre y edad entre ambos roles. Cada curso tiene una modalidad; el profesor es opcional. La inscripción vincula un aprendiz con un curso y permite varias calificaciones.

Django crea y elimina un esquema de pruebas reservado con el sufijo `_test`. El usuario de la aplicación necesita permisos sobre ese esquema. Con los nombres de `.env.example`, ejecuta una vez el siguiente comando en el contenedor dedicado. Las barras invertidas hacen que MySQL interprete los guiones bajos literalmente en el permiso.

```bash
docker exec -i academic-django-mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot' <<'SQL'
GRANT ALL PRIVILEGES ON `academic\_django\_test`.* TO 'academic_django_user'@'%';
SQL
```

```bash
.venv/bin/python manage.py check
.venv/bin/python manage.py makemigrations --check --dry-run
.venv/bin/python manage.py migrate --check
.venv/bin/python manage.py test --noinput
.venv/bin/python manage.py spectacular --validate --fail-on-warn --file /tmp/academic-django-openapi.yaml
```
