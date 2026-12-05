
# Manual de la API REST

> Este catálogo de 43 operaciones corresponde a la API REST sin framework. Para Django, consulta la [sección 15](#15-api-django-y-cliente-de-consola).

## 1. Introducción

La API REST permite acceder a las funcionalidades del Sistema de Gestión Académica mediante solicitudes HTTP y respuestas JSON.

Fue desarrollada utilizando la biblioteca estándar de Python, sin frameworks que automaticen la implementación REST.

## 2. Inicio del servidor

```bash
source .vend/bin/activate

docker compose --env-file infra/.env \
    -f infra/docker-compose.yml up -d --wait

python main_api.py
```

Dirección base:

```text
http://127.0.0.1:8000/api/v1
```

## 3. Métodos HTTP

| Método | Responsabilidad |
|---|---|
| GET | Consultar información |
| POST | Crear registros |
| PUT | Actualizar datos |
| PATCH | Modificar información específica |
| DELETE | Eliminar registros |

## 4. Distribución de endpoints

| Módulo | Total | GET | POST | PUT | PATCH | DELETE |
|---|---:|---:|---:|---:|---:|---:|
| Salud | 1 | 1 | 0 | 0 | 0 | 0 |
| Profesores | 7 | 4 | 1 | 1 | 0 | 1 |
| Aprendices | 9 | 6 | 1 | 1 | 0 | 1 |
| Cursos | 10 | 6 | 1 | 2 | 0 | 1 |
| Inscripciones | 9 | 5 | 1 | 1 | 1 | 1 |
| Calificaciones | 5 | 2 | 1 | 0 | 1 | 1 |
| Reportes | 2 | 2 | 0 | 0 | 0 | 0 |
| Total | 43 | 26 | 5 | 5 | 2 | 5 |

## 5. Formato de respuestas

Las respuestas utilizan una estructura JSON común.

Ejemplo ilustrativo de éxito:

```json
{
    "exito": true,
    "mensaje": "Operación exitosa",
    "datos": {}
}
```

Ejemplo ilustrativo de error:

```json
{
    "exito": false,
    "mensaje": "Descripción del error",
    "datos": null
}
```

El contenido de datos y los mensajes específicos dependen de la operación ejecutada.

## 6. Catálogo completo de endpoints

Todas las rutas utilizan el prefijo `/api/v1`.

### 6.1. Salud

| Método | Ruta | Descripción |
|---|---|---|
| GET | /salud | Verificar disponibilidad HTTP |

### 6.2. Profesores

| Método | Ruta | Descripción |
|---|---|---|
| GET | /profesores | Listar profesores |
| POST | /profesores | Registrar profesor |
| GET | /profesores/{documento} | Consultar profesor |
| PUT | /profesores/{documento} | Actualizar profesor |
| DELETE | /profesores/{documento} | Eliminar profesor |
| GET | /profesores/{documento}/cursos | Consultar cursos asignados |
| GET | /profesores/{documento}/aprendices | Consultar aprendices relacionados |

### 6.3. Aprendices

| Método | Ruta | Descripción |
|---|---|---|
| GET | /aprendices | Listar aprendices |
| POST | /aprendices | Registrar aprendiz |
| GET | /aprendices/{documento} | Consultar aprendiz |
| PUT | /aprendices/{documento} | Actualizar aprendiz |
| DELETE | /aprendices/{documento} | Eliminar aprendiz |
| GET | /aprendices/{documento}/cursos | Consultar cursos |
| GET | /aprendices/{documento}/inscripciones | Consultar inscripciones |
| GET | /aprendices/{documento}/calificaciones | Consultar calificaciones |
| GET | /aprendices/{documento}/rendimiento | Consultar rendimiento |

### 6.4. Cursos

| Método | Ruta | Descripción |
|---|---|---|
| GET | /cursos | Listar cursos |
| POST | /cursos | Registrar curso |
| GET | /cursos/{codigo} | Consultar curso |
| PUT | /cursos/{codigo} | Actualizar curso |
| DELETE | /cursos/{codigo} | Eliminar curso |
| PUT | /cursos/{codigo}/profesor | Asignar profesor |
| GET | /cursos/{codigo}/aprendices | Consultar aprendices |
| GET | /cursos/{codigo}/inscripciones | Consultar inscripciones |
| GET | /cursos/{codigo}/calificaciones | Consultar calificaciones |
| GET | /cursos/{codigo}/rendimiento | Consultar rendimiento |

### 6.5. Inscripciones

| Método | Ruta | Descripción |
|---|---|---|
| GET | /inscripciones | Listar inscripciones |
| POST | /inscripciones | Registrar inscripción |
| GET | /inscripciones/{codigo} | Consultar inscripción |
| PUT | /inscripciones/{codigo} | Actualizar inscripción |
| DELETE | /inscripciones/{codigo} | Eliminar inscripción |
| PATCH | /inscripciones/{codigo}/estado | Cambiar estado |
| GET | /inscripciones/{codigo}/calificaciones | Consultar notas |
| GET | /inscripciones/{codigo}/rendimiento | Consultar rendimiento |
| GET | /inscripciones/{codigo}/promedio | Consultar promedio |

### 6.6. Calificaciones

| Método | Ruta | Descripción |
|---|---|---|
| GET | /calificaciones | Listar calificaciones |
| POST | /calificaciones | Registrar calificación |
| GET | /calificaciones/{codigo} | Consultar calificación |
| PATCH | /calificaciones/{codigo} | Modificar nota |
| DELETE | /calificaciones/{codigo} | Eliminar calificación |

### 6.7. Reportes

| Método | Ruta | Descripción |
|---|---|---|
| GET | /reportes/resumen | Consultar resumen académico |
| GET | /reportes/calificaciones | Consultar reporte de notas |

## 7. Ejemplos de consumo

Los identificadores utilizados son ficticios.

Las operaciones que modifican información deben realizarse preferiblemente en el ambiente de pruebas.

### 7.1. Iniciar API de pruebas

```bash
python main_api.py --pruebas --puerto 8001
```

Desde otra terminal:

```bash
BASE=http://127.0.0.1:8001/api/v1
```

### 7.2. Consultar salud

```bash
curl -i "$BASE/salud"
```

### 7.3. Registrar profesor

```bash
curl -i -X POST "$BASE/profesores" \
    -H "Content-Type: application/json" \
    -d '{
        "nombre": "Carlos Perez",
        "documento": 1000000001,
        "edad": 35,
        "profesion": "Ingeniero",
        "codigo": 101,
        "especialidad": "Python"
    }'
```

### 7.4. Consultar profesor

```bash
curl -i "$BASE/profesores/1000000001"
```

### 7.5. Actualizar profesor

```bash
curl -i -X PUT "$BASE/profesores/1000000001" \
    -H "Content-Type: application/json" \
    -d '{
        "nombre": "Carlos Perez",
        "edad": 36,
        "profesion": "Ingeniero de sistemas",
        "codigo": 101,
        "especialidad": "Desarrollo backend"
    }'
```

### 7.6. Eliminar profesor

```bash
curl -i -X DELETE "$BASE/profesores/1000000001"
```

La eliminación únicamente se permite cuando el registro cumple las restricciones correspondientes.

### 7.7. Registrar aprendiz

```bash
curl -i -X POST "$BASE/aprendices" \
    -H "Content-Type: application/json" \
    -d '{
        "nombre": "Maria Lopez",
        "documento": 1000000002,
        "edad": 20,
        "telefono": "3001234567",
        "correo": "maria@example.com",
        "direccion": "Calle 10"
    }'
```

### 7.8. Registrar curso

```bash
curl -i -X POST "$BASE/cursos" \
    -H "Content-Type: application/json" \
    -d '{
        "codigo": "CUR-001",
        "nombre": "Python",
        "descripcion": "Fundamentos de programacion",
        "duracion_horas": 48,
        "modalidad": "complementaria"
    }'
```

### 7.9. Consultar promedio

```bash
curl -i "$BASE/inscripciones/INS-001/promedio"
```

La inscripción debe existir previamente.

### 7.10. Modificar calificación

```bash
curl -i -X PATCH "$BASE/calificaciones/NOT-001" \
    -H "Content-Type: application/json" \
    -d '{"nota": 4.5}'
```

La calificación debe existir y pertenecer a una inscripción activa.

### 7.11. Consultar reportes

```bash
curl -i "$BASE/reportes/resumen"

curl -i "$BASE/reportes/calificaciones"
```

Los ejemplos adicionales de inscripción, asignación de profesores y registro de calificaciones se encuentran en el manual de ejecución de la fase 04.

## 8. Códigos de estado HTTP

| Código | Significado |
|---:|---|
| 200 | Operación exitosa |
| 201 | Recurso creado |
| 400 | Solicitud inválida |
| 404 | Recurso inexistente |
| 405 | Método no permitido |
| 408 | Tiempo de espera agotado |
| 409 | Conflicto |
| 413 | Contenido demasiado grande |
| 415 | Formato no soportado |
| 422 | Datos inválidos |
| 500 | Error interno |
| 503 | Servicio no disponible |

## 9. Validaciones de solicitudes

La API verifica:

- Formato JSON.
- Campos obligatorios.
- Campos desconocidos.
- Tipos de datos.
- Documentos y códigos.
- Fechas.
- Modalidades.
- Estados.
- Calificaciones.
- Existencia de recursos relacionados.
- Restricciones de integridad.

## 10. Límites HTTP

El servidor establece un límite de contenido de 1 MiB y un tiempo de espera de 15 segundos.

Las solicitudes con contenido incompatible o datos inválidos se rechazan mediante respuestas HTTP controladas.

## 11. Reglas de negocio

- No registrar identificadores duplicados.
- No asignar profesores inexistentes.
- No registrar inscripciones con relaciones inexistentes.
- No duplicar inscripciones para el mismo aprendiz y curso.
- No modificar calificaciones de inscripciones no activas.
- No aceptar notas fuera del rango permitido.
- No eliminar entidades cuando existan dependencias que lo impidan.

## 12. Seguridad y limitaciones

La API utiliza validaciones, consultas parametrizadas y manejo controlado de errores.

Actualmente no dispone de:

- Autenticación HTTP.
- Autorización por roles.
- HTTPS.
- Paginación generalizada.

Su uso se limita a un entorno académico controlado.

## 13. Validación final

El 3 de diciembre de 2026 se ejecutó la suite completa con MySQL habilitado.

Resultado:

```text
Ran 723 tests in 26.409s

OK
```

Las pruebas incluyen controladores, infraestructura HTTP, persistencia, CRUD, concurrencia y manejo de errores.

## 14. Referencias

- [Arquitectura API](../fase-04/arquitectura-api.md)
- [Endpoints API](../fase-04/endpoints-api.md)
- [Manual de ejecución API](../fase-04/manual-ejecucion-api.md)
- [Registro de rutas](../../api/rutas.py)
- [Manual técnico](manual-tecnico.md)
- [Resultados de pruebas](resultados-pruebas.md)

## 15. API Django y cliente de consola

Django publica Swagger UI en `/api/docs/` y el esquema OpenAPI en `/api/schema/`. La consola y Swagger usan las mismas rutas académicas bajo `/api/v1`. El [catálogo de Django](../../django_api/README.md#rutas) describe los cuerpos y respuestas. La [matriz de la consola](../../django_api/README.md#matriz-de-las-48-operaciones-desde-la-consola) relaciona las 48 operaciones con las 59 opciones de menú.

Para usar una operación desde el navegador, inicia Django, abre [Swagger UI](http://127.0.0.1:8000/api/docs/), selecciona el método y la ruta y usa **Try it out** y **Execute**. Para una consulta inicial puedes abrir `GET /api/v1/modalidades`. La consola puede mostrar los mismos datos con `4 → 2`. Las **diferencias de formato** frente al servidor sin framework se conservan en la [guía de Django](../../django_api/README.md#diferencias-de-contrato-y-límites).
