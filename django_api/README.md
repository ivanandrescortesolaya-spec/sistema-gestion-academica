# API Django del Sistema de Gestión Académica

La aplicación `academico` implementa el [MER del proyecto](../docs/fase-01/modelo-entidad-relacion.md) con Django ORM y MySQL 8.4. Los serializadores de Django REST Framework validan las solicitudes. Las vistas coordinan las transacciones y los servicios reutilizan las reglas de roles, inscripciones y rendimiento.

## Ejecutar en local

### Requisitos y preparación

- Python 3.14 para reproducir el entorno Django auditado, con `venv` y `pip`.
- Docker con Compose y acceso al motor Docker.
- Herramientas de compilación, cabeceras de Python y de MySQL o MariaDB y `pkg-config` si no hay una distribución binaria de `mysqlclient` compatible con tu plataforma.

En Linux o macOS, desde la raíz del repositorio:

```bash
cd django_api
python3 -m venv .venv
source .venv/bin/activate
test -e .env || cp .env.example .env
```

Si `.venv` ya existe, actívalo sin volver a crearlo. Completa los valores de ejemplo en el archivo local `.env` según la [tabla de variables de entorno](#variables-de-entorno). Si MySQL ya está inicializado, usa las credenciales vigentes del contenedor. Cambiar `.env` por sí solo no actualiza las cuentas de un volumen existente.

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

## Cliente de consola

El cliente utiliza la API por HTTP y puede ejecutarse con Python 3.10 o posterior. La biblioteca estándar es suficiente para la consola. Django sigue ejecutándose en su propio entorno y proceso.

Desde la raíz del repositorio, prepara el servidor en una terminal. Si todavía no hay un archivo `.env` en `django_api/`, sigue primero las instrucciones de instalación anteriores.

```bash
cd django_api
docker compose --env-file .env -f infra/docker-compose.yml up -d --wait
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver 127.0.0.1:8000
```

Abre otra terminal en la raíz del repositorio para el cliente.

```bash
cd django_api
.venv/bin/python cliente_consola.py
```

La URL predeterminada es `http://127.0.0.1:8000/api/v1` y el tiempo de espera HTTP predeterminado es de diez segundos. Usa `--url` y `--timeout` o las variables `ACADEMICO_API_URL` y `ACADEMICO_API_TIMEOUT`. Los argumentos prevalecen sobre el entorno. La opción `--sin-color` y la variable `NO_COLOR` desactivan los colores.

```bash
.venv/bin/python cliente_consola.py --url http://127.0.0.1:8000/api/v1 --timeout 5
```

Elige una opción por número. `0` vuelve al menú anterior o sale desde el menú principal. Escribe `:cancelar` durante un formulario o presiona `Ctrl+C` para cancelar la operación actual. En ediciones, Enter conserva el valor mostrado. `:vaciar` borra la descripción opcional de una modalidad. Las eliminaciones requieren responder `s` o `sí`. En los selectores, elige por número el registro que devuelve la API. Puedes escribir notas con punto o coma decimal y no necesitas preparar JSON.

El catálogo de menús está en `consola/catalogo.py`. `menus.py` coordina los flujos, `formularios.py` recopila entradas y selecciona registros, `presentacion.py` muestra tablas y mensajes, y `http.py` traduce las operaciones a solicitudes HTTP. `configuracion.py` carga argumentos y variables de entorno, y `errores.py` define las excepciones recuperables. Django conserva la autoridad sobre las validaciones.

El [manual de usuario](../docs/fase-06/manual-usuario.md#22-uso-del-cliente-de-consola-django) incluye un recorrido por los menús, desde la consulta del servicio hasta los informes. La [sección técnica del cliente](../docs/fase-06/manual-tecnico.md#22-componentes-del-cliente-de-consola-django) relaciona cada módulo con su archivo y responsabilidad.

### Matriz de las 48 operaciones desde la consola

Las rutas son relativas a `/api/v1`. Los números indican el menú principal y la opción del submenú.

| Método | Ruta | Opciones |
| --- | --- | --- |
| POST | `/profesores` | 1 → 1 Registrar profesor |
| GET | `/profesores` | 1 → 2 Listar profesores |
| GET | `/profesores/{documento}` | 1 → 3 Buscar por documento |
| PUT | `/profesores/{documento}` | 1 → 4 Actualizar profesor |
| DELETE | `/profesores/{documento}` | 1 → 5 Eliminar profesor |
| GET | `/profesores/{documento}/cursos` | 1 → 6 Consultar cursos asignados |
| GET | `/profesores/{documento}/aprendices` | 1 → 7 Consultar aprendices asociados |
| POST | `/aprendices` | 2 → 1 Registrar aprendiz |
| GET | `/aprendices` | 2 → 2 Listar aprendices |
| GET | `/aprendices/{documento}` | 2 → 3 Buscar aprendiz |
| PUT | `/aprendices/{documento}` | 2 → 4 Actualizar aprendiz |
| DELETE | `/aprendices/{documento}` | 2 → 5 Eliminar aprendiz |
| GET | `/aprendices/{documento}/cursos` | 2 → 6 Consultar cursos |
| GET | `/aprendices/{documento}/inscripciones` | 2 → 7 Consultar inscripciones |
| GET | `/aprendices/{documento}/calificaciones` | 2 → 8 Consultar calificaciones |
| GET | `/aprendices/{documento}/rendimiento` | 2 → 9 Rendimiento por aprendiz<br>7 → 2 Rendimiento por aprendiz<br>8 → 7 Rendimiento por aprendiz |
| POST | `/cursos` | 3 → 1 Registrar curso |
| GET | `/cursos` | 3 → 2 Listar cursos |
| GET | `/cursos/{codigo}` | 3 → 3 Buscar curso |
| PUT | `/cursos/{codigo}` | 3 → 4 Actualizar curso |
| DELETE | `/cursos/{codigo}` | 3 → 5 Eliminar curso |
| PUT | `/cursos/{codigo}/profesor` | 3 → 6 Asignar o cambiar profesor responsable |
| GET | `/cursos/{codigo}/aprendices` | 3 → 7 Consultar aprendices inscritos |
| GET | `/cursos/{codigo}/inscripciones` | 3 → 8 Consultar inscripciones |
| GET | `/cursos/{codigo}/calificaciones` | 3 → 9 Consultar calificaciones |
| GET | `/cursos/{codigo}/rendimiento` | 3 → 10 Rendimiento por curso<br>7 → 1 Rendimiento por curso<br>8 → 6 Rendimiento por curso |
| POST | `/modalidades` | 4 → 1 Registrar modalidad |
| GET | `/modalidades` | 4 → 2 Listar modalidades |
| GET | `/modalidades/{id}` | 4 → 3 Consultar modalidad |
| PUT | `/modalidades/{id}` | 4 → 4 Actualizar modalidad |
| DELETE | `/modalidades/{id}` | 4 → 5 Eliminar modalidad |
| POST | `/inscripciones` | 5 → 1 Registrar inscripción |
| GET | `/inscripciones` | 5 → 2 Listar inscripciones |
| GET | `/inscripciones/{codigo}` | 5 → 3 Buscar inscripción |
| PUT | `/inscripciones/{codigo}` | 5 → 4 Actualizar inscripción |
| DELETE | `/inscripciones/{codigo}` | 5 → 5 Eliminar inscripción |
| PATCH | `/inscripciones/{codigo}/estado` | 5 → 6 Cancelar inscripción<br>5 → 7 Finalizar inscripción |
| GET | `/inscripciones/{codigo}/calificaciones` | 5 → 8 Consultar calificaciones |
| GET | `/inscripciones/{codigo}/promedio` | 5 → 9 Promedio por inscripción<br>7 → 4 Promedio por inscripción |
| GET | `/inscripciones/{codigo}/rendimiento` | 5 → 10 Rendimiento por inscripción<br>7 → 3 Rendimiento por inscripción<br>8 → 8 Rendimiento por inscripción |
| POST | `/calificaciones` | 6 → 1 Registrar calificación |
| GET | `/calificaciones` | 6 → 2 Listar calificaciones |
| GET | `/calificaciones/{codigo}` | 6 → 3 Buscar calificación |
| PATCH | `/calificaciones/{codigo}` | 6 → 4 Modificar calificación |
| DELETE | `/calificaciones/{codigo}` | 6 → 5 Eliminar calificación |
| GET | `/reportes/resumen` | 8 → 1 Resumen general |
| GET | `/reportes/calificaciones` | 8 → 2 Reporte completo de calificaciones<br>8 → 3 Promedio general<br>8 → 4 Nota máxima obtenida<br>8 → 5 Nota mínima obtenida |
| GET | `/salud` | 9 Estado de la API |

### Pruebas de la consola

La suite completa pasó 40 pruebas, incluidas 29 de Django, 10 unitarias del cliente y un flujo de integración que recorre las 59 opciones de los menús y verifica las 48 operaciones REST distintas.

```bash
.venv/bin/python -m unittest -v consola.tests.test_unidad
.venv/bin/python manage.py test consola.tests.test_integracion --noinput
.venv/bin/python manage.py test academico --noinput
.venv/bin/python manage.py test --noinput
```

La prueba de integración levanta un servidor HTTP temporal, comprueba que usa un esquema MySQL con sufijo `_test` y ejecuta las 48 operaciones desde los menús. También contrasta las solicitudes con OpenAPI y comprueba persistencia desde un segundo cliente. Usa los permisos de pruebas documentados en la sección de migraciones.

El tiempo registrado para la suite completa fue de **4,161 segundos**. Consulta el [desglose de la auditoría y la evidencia de persistencia](../docs/fase-06/resultados-pruebas.md#23-auditoría-de-django-y-del-cliente-de-consola).

### Solución de problemas del cliente

| Síntoma | Comprobación |
| --- | --- |
| La consola no se conecta | Comprueba que Django siga en ejecución y que `--url` incluya `/api/v1`. La opción `9` consulta el estado de la API. |
| Se rechaza la URL o el tiempo de espera al iniciar | Usa una URL HTTP o HTTPS con los caracteres especiales codificados. Introduce un tiempo positivo dentro del rango admitido por el sistema. |
| La salud funciona, pero las operaciones académicas fallan con `503` | Comprueba MySQL con `docker compose --env-file .env -f infra/docker-compose.yml ps` desde `django_api/` y revisa la conexión configurada en `.env`. La ruta de salud indica que Django responde. |
| La API devuelve `404`, `409` o `422` | Revisa el identificador para `404`, el estado o las dependencias del registro para `409` y el detalle del campo para `422`. |
| La prueba se detiene porque ya existe el esquema `_test` | El ejecutor protege los esquemas preexistentes. Usa la configuración de un esquema aislado disponible y consulta la sección de migraciones y pruebas. |

### Persistencia del cliente

Los formularios envían los datos por HTTP. La consola consulta el estado guardado en la API y muestra el éxito cuando recibe su confirmación. El almacenamiento corresponde a Django ORM y MySQL. En uso habitual, `academic_django` permanece en el volumen `academic_django_data` cuando cierras la consola o reinicias Django o el contenedor.

**Eliminar `academic_django_data` elimina los datos almacenados en ese volumen.** Para detener MySQL sin borrar los datos, usa `docker compose --env-file .env -f infra/docker-compose.yml stop` desde `django_api/`. Evita `docker compose down -v` si debes conservarlos. La [prueba de reinicio](../docs/fase-06/resultados-pruebas.md#persistencia-e-interoperabilidad) utilizó un contenedor y un volumen aislados.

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

La API recibe objetos JSON UTF-8 de hasta 1 MiB. Devuelve `400` por JSON inválido o cuerpo de escritura ausente, `404` por recursos inexistentes, `405` por métodos no permitidos, `409` por duplicados, dependencias o conflictos, `413` por exceso de tamaño, `415` por un formato distinto de JSON, `422` por datos inválidos y `503` por fallos de conexión con MySQL. Las respuestas de validación incluyen `errores` y las respuestas académicas envían `Cache-Control: no-store`.

### Ejemplos HTTP

```bash
BASE=http://127.0.0.1:8000/api/v1
curl -fsS "$BASE/salud"
curl -fsS "$BASE/modalidades"
curl -fsS "$BASE/reportes/resumen"
```

```json
{"exito":true,"mensaje":"Operación exitosa","datos":{"estado":"operativo","version":"v1","servicio":"Sistema de Gestión Académica"}}
```

La siguiente solicitud registra una nota en una inscripción activa existente. El código debe estar disponible en el esquema al que se envía la solicitud.

```bash
curl -i -X POST "$BASE/calificaciones" \
  -H 'Content-Type: application/json' \
  -d '{"codigo":"NOTA-1","codigo_inscripcion":"INS-1","nota":3.75}'
```

Por ejemplo, un `PATCH` a `/calificaciones/NOTA-1` con `{"nota":6}` sobre una inscripción activa devuelve `422` con `exito: false`, `datos: null` y el detalle en `errores.nota`.

## Migraciones y pruebas

`0001_initial` crea las siete tablas académicas y sus restricciones. `0002_modalidades_iniciales` registra `titulada` y `complementaria`. Persona comparte nombre y edad entre ambos roles. Cada curso tiene una modalidad; el profesor es opcional. La inscripción vincula un aprendiz con un curso y permite varias calificaciones.

Django crea un esquema reservado con el sufijo `_test` y lo elimina al finalizar la suite. El ejecutor rechaza un esquema preexistente y la opción `--keepdb`. El usuario de la aplicación necesita permisos sobre ese esquema. Con los nombres de `.env.example`, ejecuta una vez el siguiente comando en el contenedor dedicado. Las barras invertidas hacen que MySQL interprete los guiones bajos literalmente en el permiso.

```bash
docker exec -i academic-django-mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot' <<'SQL'
GRANT ALL PRIVILEGES ON `academic\_django\_test`.* TO 'academic_django_user'@'%';
SQL
```

```bash
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pip check
.venv/bin/python manage.py check
.venv/bin/python manage.py makemigrations --check --dry-run
.venv/bin/python manage.py migrate --check
.venv/bin/python -m coverage run --branch --source=academico,config.test_runner manage.py test --noinput
.venv/bin/python -m coverage report -m --omit='*/tests/*'
.venv/bin/python -m coverage json --omit='*/tests/*' -o /tmp/academic-django-coverage.json
.venv/bin/python manage.py spectacular --validate --fail-on-warn --file /tmp/academic-django-openapi.yaml
```

## Variables de entorno

| Variable | Uso |
| --- | --- |
| `DJANGO_SECRET_KEY` | Clave local de Django |
| `DJANGO_DEBUG` | Activa el modo de desarrollo y los estáticos con `runserver` cuando vale `True` |
| `DJANGO_ALLOWED_HOSTS` | Lista de hosts separados por comas |
| `MYSQL_ROOT_PASSWORD` | Inicialización de MySQL y administración de permisos desde Docker |
| `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD` | Esquema dedicado y credenciales de Django |
| `MYSQL_TEST_DATABASE` | Esquema reservado. Su nombre es el valor de `MYSQL_DATABASE` más `_test` |
| `DB_HOST`, `DB_PORT` | Dirección de Django hacia MySQL. Por defecto `127.0.0.1:3308` |
| `ACADEMICO_API_URL`, `ACADEMICO_API_TIMEOUT` | URL base y tiempo de espera del cliente. Se leen del entorno del proceso de la consola. |

## Arquitectura y MER

```mermaid
erDiagram
    PERSONA ||--o| PROFESOR : "comparte datos personales"
    PERSONA ||--o| APRENDIZ : "comparte datos personales"
    PROFESOR o|--o{ CURSO : "es responsable"
    MODALIDAD ||--o{ CURSO : "clasifica"
    APRENDIZ ||--o{ INSCRIPCION : "se inscribe"
    CURSO ||--o{ INSCRIPCION : "recibe"
    INSCRIPCION ||--o{ CALIFICACION : "contiene"
```

`models.py` define el esquema y sus restricciones. `serializers.py` separa lectura, alta y edición para mantener estables los identificadores protegidos. `views.py` reutiliza el CRUD de DRF y reserva acciones explícitas para cambios de estado, asignaciones y consultas académicas. `services.py` concentra reglas compartidas y cálculos; las vistas delimitan las transacciones. Los servicios dependen del ORM y del error de conflicto de la API. Esta dependencia es explícita y el sistema tiene una sola interfaz de escritura académica en Django.

Las claves foráneas usan `PROTECT` en Django y la integridad referencial de InnoDB en MySQL. Se bloquea `Persona` al modificar sus roles y `Inscripcion` antes de modificar su estado o notas. Los índices únicos resuelven duplicados aun con clientes concurrentes. La herencia de modelos y vistas se limita al código compartido y la composición de consultas por aprendiz o curso. La lógica de persistencia manual del sistema anterior sigue en su propia aplicación.

El esquema Django usa identificadores internos `BIGINT` y nombres de tabla con prefijo `academico_`. La modalidad tiene nombre de 50 caracteres y descripción opcional. La inscripción tiene estado de 15 caracteres y tanto la inscripción como la calificación conservan su propia fecha.

## Matriz de trazabilidad

La comparación usa las [reglas de negocio](../docs/fase-01/reglas-negocio.md), el [MER original](../docs/fase-01/modelo-entidad-relacion.md), el [SQL original](../database/schema.sql), el [manual anterior](../docs/fase-06/manual-api-rest.md) y las [rutas previas](../api/rutas.py). Las rutas de esta matriz son relativas a `/api/v1`. `Contrato` ejecuta las 48 operaciones con éxito, comprueba los datos y contrasta los pares método/ruta ejecutados con OpenAPI. Las demás columnas remiten a pruebas adicionales específicas.

| Requerimiento | Implementación anterior | Implementación Django | Rutas | Pruebas asociadas | Estado |
| --- | --- | --- | --- | --- | --- |
| Salud | Controlador de rutas | Vista DRF | `GET /salud` | Contrato y HTTP local | Verificado |
| RN-PER y RN-CRUD-30–32. Datos personales y roles | `persona` compartida por los repositorios MySQL | Documento único, dos relaciones uno a uno y operaciones atómicas sobre los roles | `/profesores`, `/aprendices` y detalles | Contrato, CRUD compartido, rollback y roles concurrentes | Verificado. El documento se devuelve como texto |
| RN-PRO y RN-CRUD-07–10. CRUD de profesor | Controlador y código profesional único | Validación, unicidad y eliminación protegida | `/profesores`, `/profesores/{documento}` | Contrato, código duplicado, límites, eliminación restringida | Verificado |
| RN-APR y RN-CRUD-12–14. CRUD de aprendiz | Controlador y validación de contacto | Teléfono textual, correo validado por Django y FK protegidas | `/aprendices`, `/aprendices/{documento}` | Contrato, tipos, correo inválido, dependencias | Verificado |
| RN-MOD. Modalidades | Catálogo SQL con dos valores iniciales | Catálogo migrado y editable, nombres únicos y eliminación restringida | `/modalidades`, `/modalidades/{id}` | Contrato, semilla, duplicado y modalidad en uso | Ampliado y verificado |
| RN-CUR y RN-CRUD-15–18. Cursos y asignación | CRUD, catálogo fijo en la API y asignación específica | CRUD, FK a catálogo y asignación o reemplazo por documento | `/cursos`, `/cursos/{codigo}`, `PUT /cursos/{codigo}/profesor` | Contrato, asignación inválida y reemplazo, códigos sensibles a mayúsculas | Verificado |
| RN-INS y RN-CRUD-19–24. Inscripciones | Repositorio con unicidad compuesta y actualizaciones condicionadas | Unicidad compuesta, fecha ISO, estado protegido y bloqueo de la inscripción | `/inscripciones`, `/inscripciones/{codigo}`, `PATCH /inscripciones/{codigo}/estado` | Contrato, duplicados concurrentes, cancelación, finalización y eliminaciones | Verificado |
| RN-CAL y RN-CRUD-25–29. Notas | DECIMAL en SQL y reglas activas en el repositorio | Decimal exacto desde JSON, FK y transacción compartida con el estado de la inscripción | `/calificaciones`, `/calificaciones/{codigo}` | Contrato, límites 0 y 5, precisión, cierre concurrente, recuperación tras reconexión | Verificado |
| Relaciones del profesor | Cursos y aprendices agrupados en el controlador | ORM con enlaces y precarga por curso | `/profesores/{documento}/{cursos,aprendices}` | Contrato, asignación y medición de consultas | Verificado |
| Relaciones de aprendiz y curso | Consultas de repositorios por documento o código | ORM con filtros y relaciones cargadas explícitamente | `/aprendices/{documento}/{cursos,inscripciones,calificaciones}`, `/cursos/{codigo}/{aprendices,inscripciones,calificaciones}` | Contrato, flujo académico y medición de consultas | Verificado |
| RN-REN. Promedio y rendimiento | Media decimal, mínimo tres notas y umbral 3.00 | Nota decimal, mismo redondeo y agregación para promedio | `/inscripciones/{codigo}/{calificaciones,promedio,rendimiento}`, `/aprendices/{documento}/rendimiento`, `/cursos/{codigo}/rendimiento` | Contrato, unidad de redondeo y estados, promedio SQL con 4 y 100 notas | Verificado |
| RN-REP. Reportes | Resumen de cinco entidades y reporte textual | Mismos conteos y reporte textual con campos JSON adicionales | `/reportes/resumen`, `/reportes/calificaciones` | Contrato, reporte vacío y con notas, medición de consultas | Verificado |
| RN-INT. Integridad relacional | PK, FK, CHECK e índices únicos en siete tablas | PK compartidas en roles, FK protegidas y restricciones ORM aplicadas en MySQL | Operaciones de escritura | Metadatos, restricciones MySQL, borrado SQL impedido y transacciones | Verificado en esquema y API |
| RN-PERST-01–09. Persistencia y concurrencia | Repositorios MySQL y pruebas dedicadas | ORM, transacciones y control del esquema de pruebas | Altas, modificaciones y consultas posteriores | Reconexión, rollback, conflictos concurrentes y verificación de esquema | Verificado |
| Contrato HTTP y documentación | JSON, 1 MiB, códigos HTTP, manual y reporte textual | Objeto JSON UTF-8, límite equivalente, errores estructurados y esquema validado | 48 operaciones, `/api/schema/` y `/api/docs/` | Contrato, JSON inválido, límites, 405, 503 simulado y HTTP sobre el servidor | Verificado con las diferencias descritas abajo |
| RN-CRUD-11 y RN-PERST-10. Consola | Búsqueda por código profesional y servicios compartidos por la consola y la API anterior | Django cubre la interfaz REST y usa un esquema independiente | Sin ruta REST anterior por código profesional | Revisión de rutas y consola anteriores | Fuera del alcance de la API Django |

### Diferencias de contrato y límites

La fila de trazabilidad de consola se refiere a la búsqueda por código profesional del sistema original. El cliente Django sí ofrece el flujo interactivo por HTTP, con las operaciones publicadas en el contrato vigente. La búsqueda de profesores en ese cliente se realiza por documento.

El JSON de Django devuelve el documento como cadena para conservar la precisión con clientes JavaScript y acepta entradas de tipo cadena o entero. En las eliminaciones devuelve `datos: null`, mientras que la API anterior incluía el identificador eliminado. `Location` se emite como URL absoluta. El campo textual `datos.reporte` convive con total, promedio, extremos y detalle estructurado. El validador de correo de Django aplica reglas más estrictas que la comprobación básica de la consola anterior.

El esquema de datos y las reglas de escritura se verificaron para la API. Las reglas que consultan varias filas, como limitar calificaciones a inscripciones activas, se aplican en las transacciones de la aplicación. Una conexión SQL con permisos de escritura puede eludirlas. La cuenta local tiene permisos sobre los esquemas de desarrollo y pruebas para ejecutar migraciones. Se reserva el entorno para uso académico en local. La API académica no exige inicio de sesión y carece de autorización por roles, HTTPS, auditoría de cambios y paginación. Los listados completos crecen con los datos. El tiempo de espera y la respuesta `408` del servidor anterior corresponden a la capa de despliegue y no se verificaron como contrato de Django.

Los listados y selectores de la consola muestran el conjunto completo de registros devuelto por la API.

## Evidencia de la auditoría

| Medición | Antes | Después |
| --- | ---: | ---: |
| Pruebas de Django aprobadas en MySQL | 16 | 29 |
| Cobertura de líneas de `academico` | 607/611 (99,35 %) | 698/702 (99,43 %) |
| Cobertura de ramas de `academico` | 71/76 (93,42 %) | 104/110 (94,55 %) |

Cobertura incluye modelos, migraciones, serializadores, servicios, vistas, rutas, errores, parser y esquema. Se omiten los archivos de pruebas del denominador. El ejecutor de pruebas, medido por separado, obtuvo 14/14 líneas y 4/4 ramas. El número mostrado por `coverage report` con `--branch` combina ambas métricas. El JSON informa líneas y ramas por separado.

Django, pip y OpenAPI pasaron sus comprobaciones. La regresión anterior aprobó 723 pruebas Python con MySQL, 77 verificaciones SQL y 9 de permisos. Swagger, sus estáticos y las rutas de lectura comprobadas respondieron por HTTP local.

El servidor MySQL reportó `8.4.13`. El catálogo confirmó siete tablas InnoDB con `utf8mb4`, siete claves primarias, siete claves foráneas, siete restricciones de unicidad adicionales, los índices de los vínculos y la precisión `DECIMAL(3,2)`. Los códigos de curso, inscripción y nota se comparan con colación binaria. Los puertos `3307` y `3308` pertenecen a contenedores distintos con volúmenes independientes. Los permisos de la cuenta de Django se limitan a `academic_django` y `academic_django_test`.

### Medición reproducible de consultas

```bash
.venv/bin/python manage.py test academico.tests.test_consultas --noinput
```

La prueba aumenta el conjunto de 1 a 25 grupos y de 12 a 300 calificaciones totales. Cuenta sentencias reales con `CaptureQueriesContext` y filas devueltas por el cursor con `execute_wrapper`.

| Operación medida | Consultas con 1 grupo | Consultas con 25 grupos |
| --- | ---: | ---: |
| Cada listado de profesores, aprendices, cursos, inscripciones y calificaciones | 1 | 1 |
| Aprendices agrupados por profesor | 3 | 3 |
| Inscripciones de un aprendiz o calificaciones de un curso | 2 | 2 |
| Rendimiento por aprendiz o curso | 3 | 3 |
| Rendimiento de una inscripción | 2 | 2 |
| Promedio de una inscripción | 2 | 2 |
| Resumen de los cinco tipos de registros | 5 | 5 |
| Reporte de calificaciones con detalle | 1 | 1 |

El número de consultas se mantuvo constante y no se observaron patrones N+1 en esas rutas. Antes del cambio, la consulta de notas para el promedio devolvía 4 o 100 filas según el conjunto. Con `COUNT` y `SUM` MySQL devuelve una fila en ambos casos. El reporte detallado reutiliza el listado unido para calcular sus estadísticas sobre el mismo conjunto de notas. Esta medición cubre consultas y filas, no latencia de producción ni capacidad bajo carga sostenida.
