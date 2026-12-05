# Manual de ejecución de la API REST

> Los comandos de esta fase corresponden al servidor `main_api.py` sin framework. Para iniciar Django y su consola en dos terminales, consulta el [arranque de Django](../../README.md#inicio-de-django-y-de-la-consola-http).

## 1. Introducción

Este documento describe el procedimiento para ejecutar y consumir la API REST del Sistema de Gestión Académica.

La API utiliza Python, la biblioteca estándar HTTP y una base de datos MySQL administrada mediante Docker Compose.

## 2. Requisitos

- Linux o sistema compatible.
- Python 3.14.4, versión utilizada durante el desarrollo.
- Git.
- Docker.
- Docker Compose.
- Entorno virtual de Python.
- Dependencias de requirements.txt.
- curl o Postman.
- Base de datos MySQL configurada.

## 3. Clonar el repositorio

```bash
git clone https://github.com/ivanandrescortesolaya-spec/sistema-gestion-academica.git

cd sistema-gestion-academica
```

Durante el desarrollo de la fase 4:

```bash
git switch feature/rest-api
```

Después de integrar la fase en develop:

```bash
git switch develop
git pull origin develop
```

## 4. Preparar el entorno virtual

Si todavía no existe:

```bash
python3 -m venv .vend
```

Activar el entorno:

```bash
source .vend/bin/activate
```

Verificar la versión:

```bash
python3 --version
```

Instalar dependencias:

```bash
python3 -m pip install -r requirements.txt
```

Verificar dependencias:

```bash
python3 -m pip check
```

## 5. Configuración de MySQL

Si el archivo de configuración todavía no existe:

```bash
cp infra/.env.example infra/.env
chmod 600 infra/.env
```

Configurar las credenciales privadas correspondientes.

No publicar infra/.env en GitHub.

Para una instalación nueva, completar previamente la inicialización de esquemas, modalidades y permisos siguiendo los manuales de las fases 2 y 3.

La creación del contenedor no garantiza por sí sola la existencia de todas las tablas y usuarios de pruebas.

## 6. Iniciar MySQL

```bash
docker compose --env-file infra/.env \
    -f infra/docker-compose.yml up -d
```

Consultar el estado:

```bash
docker compose --env-file infra/.env \
    -f infra/docker-compose.yml ps
```

Consultar los registros:

```bash
docker logs --tail 50 academic-mysql
```

## 7. Ambientes de ejecución

### Ambiente principal

```bash
python3 main_api.py
```

Base de datos:

```text
sistema_gestion_academica
```

### Ambiente de pruebas

```bash
python3 main_api.py --pruebas
```

Base de datos:

```text
sistema_gestion_academica_test
```

Se recomienda utilizar el ambiente de pruebas durante las demostraciones que registren o modifiquen información.

### Puerto alternativo

```bash
python3 main_api.py --pruebas --puerto 8001
```

### Consultar argumentos disponibles

```bash
python3 main_api.py --help
```

## 8. Inicio del servidor

Salida ilustrativa esperada:

```text
============================================================
API REST - SISTEMA DE GESTIÓN ACADÉMICA
============================================================
Conexión con MySQL: establecida
Ambiente: PRUEBAS
URL base: http://127.0.0.1:8000/api/v1
Endpoints: 34
Estado del servidor: http://127.0.0.1:8000/api/v1/salud
Presiona Ctrl+C para detener el servidor
============================================================
```

Mantener esta terminal abierta mientras se realizan las solicitudes.

## 9. Comprobar el servidor

Desde una segunda terminal:

```bash
curl -i http://127.0.0.1:8000/api/v1/salud
```

Visualizar JSON:

```bash
curl -sS http://127.0.0.1:8000/api/v1/salud |
    python3 -m json.tool
```

## 10. Consultar los módulos

```bash
for ruta in \
    salud \
    profesores \
    aprendices \
    cursos \
    inscripciones \
    calificaciones \
    reportes/resumen \
    reportes/calificaciones
do
    echo
    echo "===== $ruta ====="

    curl -sS \
        "http://127.0.0.1:8000/api/v1/$ruta" |
        python3 -m json.tool
done
```

## 11. Demostración de operaciones académicas

Ejecutar los siguientes ejemplos exclusivamente en el ambiente de pruebas.

Los identificadores son ilustrativos y deben estar disponibles antes de realizar el registro.

Las operaciones crean registros persistentes. No se eliminan automáticamente al detener el servidor.

### Registrar profesor

```bash
curl -i -X POST \
    http://127.0.0.1:8000/api/v1/profesores \
    -H "Content-Type: application/json" \
    -d '{
        "nombre": "Profesor Demo",
        "documento": 1000000001,
        "edad": 35,
        "profesion": "Ingeniero",
        "codigo": 1001,
        "especialidad": "Python"
    }'
```

### Registrar aprendiz

```bash
curl -i -X POST \
    http://127.0.0.1:8000/api/v1/aprendices \
    -H "Content-Type: application/json" \
    -d '{
        "nombre": "Aprendiz Demo",
        "documento": 1000000002,
        "edad": 22,
        "telefono": "3001234567",
        "correo": "aprendiz@example.com",
        "direccion": "Dirección de ejemplo"
    }'
```

### Registrar curso

```bash
curl -i -X POST \
    http://127.0.0.1:8000/api/v1/cursos \
    -H "Content-Type: application/json" \
    -d '{
        "codigo": "CUR-DEMO",
        "nombre": "Python",
        "descripcion": "Curso de demostración",
        "duracion_horas": 48,
        "modalidad": "complementaria"
    }'
```

### Asignar profesor

```bash
curl -i -X PUT \
    http://127.0.0.1:8000/api/v1/cursos/CUR-DEMO/profesor \
    -H "Content-Type: application/json" \
    -d '{"documento": 1000000001}'
```

### Registrar inscripción

```bash
curl -i -X POST \
    http://127.0.0.1:8000/api/v1/inscripciones \
    -H "Content-Type: application/json" \
    -d '{
        "codigo": "INS-DEMO",
        "documento_aprendiz": 1000000002,
        "codigo_curso": "CUR-DEMO"
    }'
```

### Registrar tres calificaciones

```bash
for numero in 1 2 3
do
    nota=$((numero + 2))

    curl -i -X POST \
        http://127.0.0.1:8000/api/v1/calificaciones \
        -H "Content-Type: application/json" \
        -d "{
            \"codigo\": \"NOT-DEMO-$numero\",
            \"codigo_inscripcion\": \"INS-DEMO\",
            \"nota\": $nota
        }"

    echo
done
```

### Consultar promedio

```bash
curl -sS \
    http://127.0.0.1:8000/api/v1/inscripciones/INS-DEMO/promedio |
    python3 -m json.tool
```

Promedio esperado: 4.00.

### Modificar calificación

```bash
curl -i -X PATCH \
    http://127.0.0.1:8000/api/v1/calificaciones/NOT-DEMO-1 \
    -H "Content-Type: application/json" \
    -d '{"nota": 4.0}'
```

Consultar nuevamente el promedio.

Resultado esperado: 4.33.

### Finalizar inscripción

```bash
curl -i -X PATCH \
    http://127.0.0.1:8000/api/v1/inscripciones/INS-DEMO/estado \
    -H "Content-Type: application/json" \
    -d '{"estado": "Finalizada"}'
```

### Comprobar restricción académica

```bash
curl -i -X PATCH \
    http://127.0.0.1:8000/api/v1/calificaciones/NOT-DEMO-1 \
    -H "Content-Type: application/json" \
    -d '{"nota": 5.0}'
```

Resultado esperado: HTTP 409.

## 12. Consumir la API mediante Postman

1. Abrir Postman.
2. Crear una nueva solicitud HTTP.
3. Seleccionar el método correspondiente.
4. Introducir la URL del endpoint.
5. Para POST, PUT o PATCH, seleccionar Body.
6. Seleccionar raw y JSON.
7. Introducir el objeto JSON.
8. Presionar Send.
9. Revisar el código HTTP y la respuesta.

Puede configurarse una variable base_url con el valor:

```text
http://127.0.0.1:8000/api/v1
```

Ejemplo:

```text
{{base_url}}/profesores
```

## 13. Ejecutar el aplicativo de consola

La interfaz de consola continúa disponible:

```bash
python3 main.py
```

La consola y la API reutilizan la lógica académica y la persistencia.

## 14. Ejecutar pruebas de regresión

Validar sintaxis:

```bash
python3 -m compileall -q api main_api.py
```

Ejecutar pruebas automatizadas:

```bash
RUN_MYSQL_TESTS=1 python3 -m unittest discover -s tests -v
```

Ejecución resumida:

```bash
RUN_MYSQL_TESTS=1 python3 -m unittest discover -s tests -q
```

## 15. Solución de problemas

| Problema | Acción recomendada |
|---|---|
| ModuleNotFoundError | Activar entorno virtual e instalar dependencias |
| Error de conexión MySQL | Verificar contenedor y configuración |
| Puerto ocupado | Utilizar --puerto 8001 |
| HTTP 400 | Revisar estructura JSON |
| HTTP 404 | Revisar ruta e identificador |
| HTTP 405 | Revisar método HTTP |
| HTTP 409 | Revisar duplicados o estado del recurso |
| HTTP 415 | Utilizar application/json |
| HTTP 422 | Revisar campos y valores |
| HTTP 500 | Consultar registros del servidor |
| HTTP 503 | Verificar disponibilidad de MySQL |

Consultar puertos locales:

```bash
ss -ltnp
```

## 16. Detener la API

En la terminal del servidor, presionar Ctrl+C.

El servidor cerrará su socket mediante server_close.

## 17. Detener MySQL

```bash
docker compose --env-file infra/.env \
    -f infra/docker-compose.yml stop
```

Los datos persistentes se conservan.

No utilizar docker compose down -v si se desea conservar el volumen de MySQL.

## 18. Consideraciones de seguridad

- Utilizar localhost.
- No publicar credenciales.
- Utilizar la base de datos de pruebas para demostraciones.
- No exponer el servidor directamente a Internet.
- No utilizar información personal real en pruebas.
- No considerar el servidor una implementación de producción.

## 19. Conclusión

La API permite consultar y gestionar información académica mediante solicitudes HTTP, manteniendo la persistencia en MySQL y la separación de responsabilidades del aplicativo.

## 20. Actualización posterior: ejecución del CRUD completo

La versión ampliada del Sistema de Gestión Académica
incorpora operaciones CRUD mediante 43 endpoints REST.

### 20.1. Preparar el entorno

Desde la raíz del proyecto:

```bash
source .vend/bin/activate

python3 -m pip install -r requirements.txt
python3 -m pip check
```

### 20.2. Iniciar MySQL

```bash
docker compose --env-file infra/.env \
    -f infra/docker-compose.yml up -d --wait
```

Verificar el estado:

```bash
docker compose --env-file infra/.env \
    -f infra/docker-compose.yml ps
```

### 20.3. Iniciar la API en ambiente de pruebas

```bash
python3 main_api.py --pruebas
```

La versión actual dispone de 43 endpoints.

Mantener abierta la terminal del servidor.

### 20.4. Configurar la URL base

Desde una segunda terminal:

```bash
BASE_URL="http://127.0.0.1:8000/api/v1"
```

Verificar el servidor:

```bash
curl -i "$BASE_URL/salud"
```

Los siguientes ejemplos deben ejecutarse
exclusivamente en el ambiente de pruebas.

Los registros utilizados deben pertenecer
a una demostración autorizada.

## 21. Actualización de recursos

Los siguientes ejemplos utilizan los
identificadores registrados en la sección 11.

Las actualizaciones de inscripciones y
calificaciones deben realizarse antes de
finalizar o cancelar la inscripción.

### 21.1. Actualizar profesor

```bash
curl -i -X PUT \
    "$BASE_URL/profesores/1000000001" \
    -H "Content-Type: application/json" \
    -d '{
        "nombre": "Profesor actualizado",
        "edad": 36,
        "profesion": "Ingeniero de sistemas",
        "codigo": 1001,
        "especialidad": "Python y MySQL"
    }'
```

Resultado esperado: HTTP 200.

Verificar:

```bash
curl -sS "$BASE_URL/profesores/1000000001" |
    python3 -m json.tool
```

### 21.2. Actualizar aprendiz

```bash
curl -i -X PUT \
    "$BASE_URL/aprendices/1000000002" \
    -H "Content-Type: application/json" \
    -d '{
        "nombre": "Aprendiz actualizado",
        "edad": 23,
        "telefono": "3101234567",
        "correo": "actualizado@example.com",
        "direccion": "Nueva dirección"
    }'
```

Resultado esperado: HTTP 200.

Verificar:

```bash
curl -sS "$BASE_URL/aprendices/1000000002" |
    python3 -m json.tool
```

### 21.3. Actualizar curso

```bash
curl -i -X PUT \
    "$BASE_URL/cursos/CUR-DEMO" \
    -H "Content-Type: application/json" \
    -d '{
        "nombre": "Python avanzado",
        "descripcion": "Curso actualizado",
        "duracion_horas": 60,
        "modalidad": "complementaria"
    }'
```

Resultado esperado: HTTP 200.

Verificar:

```bash
curl -sS "$BASE_URL/cursos/CUR-DEMO" |
    python3 -m json.tool
```

### 21.4. Actualizar inscripción

```bash
curl -i -X PUT \
    "$BASE_URL/inscripciones/INS-DEMO" \
    -H "Content-Type: application/json" \
    -d '{"fecha_inscripcion": "2026-11-28"}'
```

Resultado esperado: HTTP 200 cuando la
inscripción se encuentra activa.

Verificar:

```bash
curl -sS "$BASE_URL/inscripciones/INS-DEMO" |
    python3 -m json.tool
```

### 21.5. Actualizar calificación

```bash
curl -i -X PATCH \
    "$BASE_URL/calificaciones/NOT-DEMO-1" \
    -H "Content-Type: application/json" \
    -d '{"nota": 4.8}'
```

Resultado esperado: HTTP 200 cuando la
inscripción se encuentra activa.

Verificar:

```bash
curl -sS "$BASE_URL/calificaciones/NOT-DEMO-1" |
    python3 -m json.tool
```

## 22. Eliminación de recursos

Las solicitudes DELETE no deben contener
un cuerpo JSON.

Para demostrar las eliminaciones, utilizar
registros temporales creados específicamente
para esta actividad.

No finalizar ni cancelar la inscripción
utilizada en esta demostración.

### 22.1. Comprobar eliminación restringida

Intentar eliminar un profesor que tiene
un curso asignado:

```bash
curl -i -X DELETE \
    "$BASE_URL/profesores/1000000001"
```

Resultado esperado: HTTP 409.

Intentar eliminar un curso que tiene
inscripciones asociadas:

```bash
curl -i -X DELETE \
    "$BASE_URL/cursos/CUR-DEMO"
```

Resultado esperado: HTTP 409.

Intentar eliminar una inscripción que
contiene calificaciones:

```bash
curl -i -X DELETE \
    "$BASE_URL/inscripciones/INS-DEMO"
```

Resultado esperado: HTTP 409.

### 22.2. Eliminar calificaciones

```bash
curl -i -X DELETE \
    "$BASE_URL/calificaciones/NOT-DEMO-1"
```

Resultado esperado: HTTP 200.

Consultar el rendimiento:

```bash
curl -sS \
    "$BASE_URL/inscripciones/INS-DEMO/rendimiento" |
    python3 -m json.tool
```

Si solamente quedan dos calificaciones,
el rendimiento debe ser Pendiente.

Eliminar las calificaciones restantes:

```bash
curl -i -X DELETE \
    "$BASE_URL/calificaciones/NOT-DEMO-2"

curl -i -X DELETE \
    "$BASE_URL/calificaciones/NOT-DEMO-3"
```

Verificar que una calificación eliminada
ya no existe:

```bash
curl -i "$BASE_URL/calificaciones/NOT-DEMO-1"
```

Resultado esperado: HTTP 404.

### 22.3. Eliminar inscripción

Después de eliminar todas las calificaciones:

```bash
curl -i -X DELETE \
    "$BASE_URL/inscripciones/INS-DEMO"
```

Resultado esperado: HTTP 200 si la inscripción
continúa activa.

Verificar:

```bash
curl -i "$BASE_URL/inscripciones/INS-DEMO"
```

Resultado esperado: HTTP 404.

### 22.4. Eliminar curso

```bash
curl -i -X DELETE \
    "$BASE_URL/cursos/CUR-DEMO"
```

Resultado esperado: HTTP 200 si el curso
no tiene otras inscripciones.

### 22.5. Eliminar aprendiz

```bash
curl -i -X DELETE \
    "$BASE_URL/aprendices/1000000002"
```

Resultado esperado: HTTP 200 si el aprendiz
no tiene otras inscripciones.

### 22.6. Eliminar profesor

```bash
curl -i -X DELETE \
    "$BASE_URL/profesores/1000000001"
```

Resultado esperado: HTTP 200 si el profesor
no tiene otros cursos asignados.

### 22.7. Verificar registros eliminados

```bash
curl -i "$BASE_URL/profesores/1000000001"
curl -i "$BASE_URL/aprendices/1000000002"
curl -i "$BASE_URL/cursos/CUR-DEMO"
curl -i "$BASE_URL/inscripciones/INS-DEMO"
curl -i "$BASE_URL/calificaciones/NOT-DEMO-1"
```

Resultado esperado: HTTP 404 para cada
recurso eliminado correctamente.

## 23. Orden de eliminación

```mermaid
flowchart TD
    A[Eliminar calificaciones] --> B[Eliminar inscripción activa]
    B --> C[Eliminar curso]
    B --> D[Eliminar aprendiz]
    C --> E[Eliminar profesor]
```

Este orden permite respetar las relaciones
de integridad referencial.

Las inscripciones canceladas o finalizadas
no pueden eliminarse mediante las operaciones
ordinarias de la API.

No se deben deshabilitar las restricciones
de MySQL para forzar eliminaciones.

## 24. Utilización de Postman para CRUD

| Operación | Método | Configuración |
|---|---|---|
| Crear | POST | Body raw JSON |
| Consultar | GET | Sin cuerpo |
| Actualizar | PUT | Body raw JSON |
| Modificar parcialmente | PATCH | Body raw JSON |
| Eliminar | DELETE | Sin cuerpo |

Configurar la variable base_url:

```text
http://127.0.0.1:8000/api/v1
```

Verificar el código HTTP y el contenido
de la respuesta después de cada solicitud.

## 25. Ejecutar las pruebas actualizadas

### 25.1. Validar sintaxis

```bash
python3 -m compileall -q \
    api personas cursos inscripciones \
    calificaciones persistencia tests \
    main.py main_api.py gestion_academica.py
```

### 25.2. Ejecutar todas las pruebas

```bash
RUN_MYSQL_TESTS=1 python3 -m unittest discover -s tests -t . -v
```

### 25.3. Ejecutar en modo resumido

```bash
RUN_MYSQL_TESTS=1 python3 -m unittest discover -s tests -t . -q
```

Resultado confirmado después de integrar
el Pull Request #24:

```text
Ran 723 tests in 38.364s

OK
```

El tiempo puede variar según el equipo.

### 25.4. Ejecutar sin integración MySQL

```bash
RUN_MYSQL_TESTS=0 python3 -m unittest discover -s tests -t . -q
```

Las pruebas que requieren MySQL se omiten
cuando la integración no está habilitada.

## 26. Consideraciones para la demostración

- Verificar que MySQL esté operativo.
- Iniciar la API con el argumento --pruebas.
- Confirmar que se encuentran registradas 43 rutas.
- Utilizar identificadores temporales disponibles.
- Demostrar las operaciones de creación y consulta.
- Demostrar las operaciones de actualización.
- Demostrar las restricciones de eliminación.
- Eliminar únicamente registros de demostración.
- No finalizar la inscripción utilizada para
  demostrar eliminaciones.
- Ejecutar la regresión completa.

## 27. Conclusión de la actualización

La API REST permite ejecutar operaciones
CRUD completas mediante solicitudes HTTP.

Las operaciones respetan las restricciones
académicas y conservan la persistencia
mediante MySQL.

La versión ampliada dispone de 43 endpoints
y una regresión general de 723 pruebas
automatizadas aprobadas.