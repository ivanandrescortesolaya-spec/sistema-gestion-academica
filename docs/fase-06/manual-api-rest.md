# Manual de la API REST

## 1. Objetivo y alcance

Documentar el servicio HTTP actual mediante contraste de rutas y controladores implementados.

## 2. Requisitos o conceptos previos

La API usa `http.server` de la biblioteca estándar, JSON y persistencia MySQL. URL base: `http://127.0.0.1:8000/api/v1`.

## 3. Desarrollo paso a paso

Iniciar con `python main_api.py`; el proceso crea el sistema MySQL y servidor local. Salud: `curl http://127.0.0.1:8000/api/v1/salud`. Solicitudes con cuerpo envían `Content-Type: application/json`. Las respuestas usan `{ "exito": true, "mensaje": "...", "datos": ... }`.

El registro actual de `api/rutas.py` tiene 43 rutas:

| Área | Rutas | GET | POST | PUT | PATCH | DELETE |
|---|---:|---:|---:|---:|---:|---:|
| Salud | 1 | 1 | 0 | 0 | 0 | 0 |
| Profesores | 7 | 4 | 1 | 1 | 0 | 1 |
| Aprendices | 9 | 7 | 1 | 1 | 0 | 1 |
| Cursos | 10 | 6 | 1 | 2 | 0 | 1 |
| Inscripciones | 9 | 5 | 1 | 1 | 1 | 1 |
| Calificaciones | 5 | 2 | 1 | 0 | 1 | 1 |
| Reportes | 2 | 2 | 0 | 0 | 0 | 0 |
| **Total** | **43** | **27** | **5** | **5** | **2** | **5** |

Nota: la distribución histórica mencionada en la solicitud (26 GET) no coincide con el registro actual: el código suma 27 GET y 43 rutas.

### Catálogo completo

| Grupo | Método y ruta relativa a `/api/v1` |
|---|---|
| Salud | `GET /salud` |
| Profesores | `GET /profesores`; `POST /profesores`; `GET /profesores/{documento}`; `PUT /profesores/{documento}`; `DELETE /profesores/{documento}`; `GET /profesores/{documento}/cursos`; `GET /profesores/{documento}/aprendices` |
| Aprendices | `GET /aprendices`; `POST /aprendices`; `GET /aprendices/{documento}`; `PUT /aprendices/{documento}`; `DELETE /aprendices/{documento}`; `GET /aprendices/{documento}/cursos`; `GET /aprendices/{documento}/inscripciones`; `GET /aprendices/{documento}/calificaciones`; `GET /aprendices/{documento}/rendimiento` |
| Cursos | `GET /cursos`; `POST /cursos`; `GET /cursos/{codigo}`; `PUT /cursos/{codigo}`; `DELETE /cursos/{codigo}`; `PUT /cursos/{codigo}/profesor`; `GET /cursos/{codigo}/aprendices`; `GET /cursos/{codigo}/inscripciones`; `GET /cursos/{codigo}/calificaciones`; `GET /cursos/{codigo}/rendimiento` |
| Inscripciones | `GET /inscripciones`; `POST /inscripciones`; `GET /inscripciones/{codigo}`; `PUT /inscripciones/{codigo}`; `DELETE /inscripciones/{codigo}`; `PATCH /inscripciones/{codigo}/estado`; `GET /inscripciones/{codigo}/calificaciones`; `GET /inscripciones/{codigo}/rendimiento`; `GET /inscripciones/{codigo}/promedio` |
| Calificaciones | `GET /calificaciones`; `POST /calificaciones`; `GET /calificaciones/{codigo}`; `PATCH /calificaciones/{codigo}`; `DELETE /calificaciones/{codigo}` |
| Reportes | `GET /reportes/resumen`; `GET /reportes/calificaciones` |

Las rutas CRUD crean con POST, consultan con GET, actualizan con PUT/PATCH y eliminan con DELETE, sujeto a reglas de negocio. Asignación de profesor también usa PUT; los estados de inscripción y nota usan PATCH.

Ejemplo de creación ficticia:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/cursos \
  -H 'Content-Type: application/json' \
  -d '{"codigo":"CUR-001","nombre":"Python","descripcion":"Curso de ejemplo","duracion_horas":48,"modalidad":"complementaria"}'
```

Validaciones de transporte: objeto JSON requerido en POST/PUT/PATCH, no admite claves duplicadas ni `Transfer-Encoding`, límite de 1 MiB, timeout de socket 15 s. Los validadores y modelos comprueban identificadores, modalidad, campos y notas 0–5 con máximo de dos decimales en API/persistencia.

## 4. Ejemplos y evidencias

```http
GET /api/v1/salud HTTP/1.1
Host: 127.0.0.1:8000
```

Respuestas contemplan 200 éxito, 201 creación, 400 solicitud inválida, 404 ruta/recurso ausente, 405 método, 409 conflicto, 413 contenido grande, 415 tipo no soportado, 422 validación, 500 error interno y 503 indisponibilidad de persistencia. Códigos concretos dependen del caso/controlador.

## 5. Validación y limitaciones

Las guías de fase 04 documentan originalmente 34 rutas y contienen una actualización posterior a 43; este catálogo se contrastó con `api/rutas.py`. El servidor es local, sin autenticación, autorización ni HTTPS; tampoco implementa paginación. Esos elementos son limitaciones, no garantías de producción.

## 6. Referencias internas

[Endpoints fase 04](../fase-04/endpoints-api.md), [arquitectura fase 04](../fase-04/arquitectura-api.md), [rutas](../../api/rutas.py), [servidor](../../api/servidor.py), [controladores](../../api/controladores/), [arranque](../../main_api.py).
