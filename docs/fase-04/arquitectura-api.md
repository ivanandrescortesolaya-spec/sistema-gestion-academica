# Arquitectura de la API REST

## 1. Introducción

La cuarta fase del Sistema de Gestión Académica incorpora una API REST que permite acceder a las funcionalidades académicas mediante solicitudes HTTP y respuestas JSON.

La implementación reutiliza la lógica de negocio desarrollada en las fases anteriores y mantiene la persistencia de información mediante MySQL.

## 2. Objetivos

- Exponer las funcionalidades académicas mediante HTTP.
- Reutilizar las entidades y servicios existentes.
- Mantener la persistencia de datos en MySQL.
- Estandarizar las solicitudes y respuestas JSON.
- Aplicar programación orientada a objetos y principios SOLID.
- Separar la comunicación HTTP de la lógica de negocio.
- Implementar una API sin frameworks REST externos.

## 3. Tecnologías utilizadas

| Tecnología | Responsabilidad |
|---|---|
| Python 3.14.4 | Lenguaje de programación |
| http.server | Servidor HTTP |
| ThreadingHTTPServer | Procesamiento concurrente |
| urllib.parse | Procesamiento de rutas |
| json | Serialización y deserialización |
| HTTPStatus | Códigos de respuesta HTTP |
| argparse | Argumentos de ejecución |
| logging | Registro de eventos |
| MySQL 8.4 | Persistencia relacional |
| mysql-connector-python | Comunicación con MySQL |
| Docker Compose | Infraestructura de base de datos |
| unittest | Pruebas automatizadas |
| Git y GitHub | Control de versiones |

## 4. Arquitectura por capas

```mermaid
flowchart TD
    A[Cliente HTTP] --> B[Servidor HTTP]
    B --> C[Enrutador]
    C --> D[Controladores]
    D --> E[GestionAcademica]
    E --> F[Contratos de gestion]
    F --> G[Repositorios MySQL]
    G --> H[ConexionMySQL]
    H --> I[(MySQL)]
```

La arquitectura separa la comunicación HTTP, la lógica académica y el acceso a datos.

## 5. Estructura de archivos

```text
api/
├── __init__.py
├── enrutador.py
├── excepciones.py
├── respuestas.py
├── rutas.py
├── serializadores.py
├── servidor.py
├── validaciones.py
└── controladores/
    ├── __init__.py
    ├── profesores.py
    ├── aprendices.py
    ├── cursos.py
    ├── inscripciones.py
    ├── calificaciones.py
    └── reportes.py

main_api.py
```

## 6. Responsabilidades de los componentes

| Componente | Responsabilidad |
|---|---|
| __init__.py | Configuración general de la API |
| enrutador.py | Resolución de rutas y métodos HTTP |
| excepciones.py | Representación de errores HTTP |
| respuestas.py | Construcción de respuestas JSON |
| rutas.py | Registro de los endpoints |
| serializadores.py | Conversión de entidades a diccionarios |
| servidor.py | Recepción y procesamiento de solicitudes |
| validaciones.py | Validación de datos de entrada |
| controladores/ | Coordinación de operaciones académicas |
| main_api.py | Inicialización del servidor y MySQL |

## 7. Controladores

La API dispone de seis controladores.

| Controlador | Responsabilidad | Endpoints |
|---|---|---:|
| ControladorProfesores | Gestión de profesores | 5 |
| ControladorAprendices | Gestión de aprendices | 7 |
| ControladorCursos | Gestión de cursos | 8 |
| ControladorInscripciones | Gestión de inscripciones | 7 |
| ControladorCalificaciones | Gestión de calificaciones | 4 |
| ControladorReportes | Consultas y reportes | 2 |

Adicionalmente, existe un endpoint de salud del servidor.

Total: 34 endpoints.

## 8. Flujo de una solicitud HTTP

```mermaid
sequenceDiagram
    participant C as Cliente
    participant S as Servidor HTTP
    participant R as Enrutador
    participant A as Controlador
    participant G as GestionAcademica
    participant P as Repositorio
    participant M as MySQL

    C->>S: Solicitud HTTP con JSON
    S->>S: Validar contenido
    S->>R: Resolver metodo y ruta
    R->>A: Ejecutar controlador
    A->>A: Validar datos
    A->>G: Ejecutar operacion academica
    G->>P: Solicitar operacion persistente
    P->>M: Ejecutar SQL
    M-->>P: Resultado
    P-->>G: Entidad o resultado
    G-->>A: Resultado academico
    A-->>R: Respuesta
    R-->>S: Respuesta HTTP
    S-->>C: Codigo HTTP y JSON
```

## 9. Métodos HTTP

| Método | Uso |
|---|---|
| GET | Consultar recursos |
| POST | Registrar recursos |
| PUT | Asignar profesor a un curso |
| PATCH | Modificar calificaciones o estados |

No se implementa DELETE como operación académica debido a las reglas de conservación de registros.

## 10. Versionamiento

La API utiliza el prefijo:

```text
/api/v1
```

URL local predeterminada:

```text
http://127.0.0.1:8000/api/v1
```

El versionamiento permite incorporar futuras modificaciones mediante nuevas versiones de la API.

## 11. Formato de comunicación

Las solicitudes que contienen datos utilizan:

```http
Content-Type: application/json
```

Las respuestas se transmiten mediante JSON codificado en UTF-8.

Ejemplo ilustrativo de respuesta:

```json
{
    "exito": true,
    "mensaje": "Operación exitosa",
    "datos": {}
}
```

## 12. Programación orientada a objetos

### Encapsulamiento

Las entidades académicas mantienen sus atributos privados y utilizan propiedades para controlar el acceso y la modificación de sus datos.

### Herencia

Profesor y Aprendiz heredan de Persona.

ManejadorHTTP hereda de BaseHTTPRequestHandler.

### Abstracción

Los contratos de gestión permiten utilizar diferentes implementaciones de almacenamiento sin modificar GestionAcademica.

### Polimorfismo

Las implementaciones en memoria y los repositorios MySQL pueden proporcionar las operaciones requeridas por los contratos de gestión.

## 13. Principios SOLID

### SRP: responsabilidad única

El servidor, el enrutador, los controladores, los validadores y los serializadores tienen responsabilidades diferenciadas.

### OCP: abierto y cerrado

El registro de rutas facilita incorporar nuevos endpoints sin reescribir el mecanismo central de enrutamiento.

### LSP: sustitución de Liskov

La arquitectura permite sustituir implementaciones de gestión compatibles con sus contratos.

Las diferencias de comportamiento entre almacenamiento en memoria y MySQL deben verificarse mediante pruebas.

### ISP: segregación de interfaces

Los contratos académicos se encuentran separados según sus responsabilidades.

### DIP: inversión de dependencias

GestionAcademica depende de contratos de gestión y recibe sus implementaciones mediante inyección de dependencias.

## 14. Integración con MySQL

```mermaid
flowchart TD
    A[main_api.py] --> B[crear_sistema_mysql]
    B --> C[ConfiguracionBD]
    B --> D[ConexionMySQL]
    B --> E[Repositorios]
    E --> F[GestionAcademica]
    F --> G[Controladores]
    G --> H[Enrutador]
    H --> I[Servidor HTTP]
```

La fábrica crea las implementaciones persistentes y las inyecta en GestionAcademica.

El servidor verifica la conexión inicial con MySQL antes de comenzar a recibir solicitudes.

## 15. Ambientes de ejecución

| Ambiente | Base de datos |
|---|---|
| Principal | sistema_gestion_academica |
| Pruebas | sistema_gestion_academica_test |

El argumento --pruebas permite seleccionar el ambiente de pruebas.

## 16. Validación y protección de solicitudes

La implementación incorpora:

- Validación de datos JSON.
- Rechazo de campos JSON duplicados.
- Rechazo de constantes JSON no permitidas.
- Validación de Content-Length.
- Rechazo de Transfer-Encoding.
- Validación del tipo de contenido.
- Límite de contenido de 1 MiB.
- Tiempo de espera del socket de 15 segundos.
- Validación de documentos y códigos.
- Validación de notas entre 0.0 y 5.0.
- Validación de modalidades y estados.
- Manejo centralizado de errores.

Las respuestas incluyen los encabezados Cache-Control: no-store y X-Content-Type-Options: nosniff.

El servidor evita registrar las rutas completas en su registro ordinario de solicitudes.

## 17. Concurrencia

ThreadingHTTPServer permite procesar solicitudes mediante múltiples hilos.

Los repositorios utilizan conexiones y transacciones para ejecutar operaciones persistentes.

La existencia de procesamiento multihilo no constituye por sí sola una garantía de ausencia de condiciones de carrera.

Las pruebas específicas de concurrencia se desarrollarán en la fase 5.

## 18. Alcance y limitaciones

La API está destinada a un entorno académico local.

Actualmente:

- Utiliza HTTP/1.0.
- Escucha en 127.0.0.1.
- No implementa autenticación.
- No implementa autorización por roles.
- No utiliza HTTPS.
- No implementa paginación.
- No dispone de limitación de solicitudes por cliente.
- No implementa eliminación de recursos mediante HTTP.

El endpoint de salud verifica la respuesta del servidor, pero no realiza una nueva consulta a MySQL en cada solicitud.

No se considera una implementación preparada para producción.

## 19. Resultados de validación

Durante la fase 4 se comprobaron:

- 34 endpoints.
- 235 pruebas automatizadas de regresión.
- 100 comprobaciones temporales de integración HTTP y MySQL.
- Recuperación de información persistente.
- Aplicación de reglas de negocio.
- Limpieza de registros temporales.

## 20. Conclusión

La arquitectura permite utilizar las funcionalidades académicas mediante una API REST, conservando el aplicativo de consola, la lógica de negocio y la persistencia desarrolladas anteriormente.

La siguiente fase incorporará pruebas automatizadas permanentes de la API.

## 21. Actualización posterior: arquitectura REST con CRUD completo

La ampliación incorporada mediante el Pull Request #24
completa las operaciones de creación, consulta,
actualización y eliminación de las cinco entidades
principales del Sistema de Gestión Académica.

La implementación conserva la arquitectura por capas,
los seis controladores existentes y la persistencia MySQL.

### 21.1. Arquitectura actualizada

```mermaid
flowchart TD
    A[Cliente HTTP] --> B[Servidor HTTP]
    B --> C[Enrutador]
    C --> D[Controladores CRUD]
    D --> E[Validaciones]
    D --> F[GestionAcademica]
    F --> G[Contratos de gestión]
    G --> H[Repositorios MySQL]
    H --> I[ConexionMySQL]
    I --> J[(MySQL 8.4)]
```

### 21.2. Distribución actual de endpoints

| Controlador | Anterior | Actual |
|---|---:|---:|
| ControladorProfesores | 5 | 7 |
| ControladorAprendices | 7 | 9 |
| ControladorCursos | 8 | 10 |
| ControladorInscripciones | 7 | 9 |
| ControladorCalificaciones | 4 | 5 |
| ControladorReportes | 2 | 2 |
| Salud | 1 | 1 |
| Total | 34 | 43 |

### 21.3. Métodos HTTP implementados

| Método | Responsabilidad | Cantidad |
|---|---|---:|
| GET | Consultar recursos | 26 |
| POST | Crear recursos | 5 |
| PUT | Actualizar recursos y asignar profesores | 5 |
| PATCH | Modificar notas y estados | 2 |
| DELETE | Eliminar recursos | 5 |
| Total | | 43 |

### 21.4. Cobertura funcional del CRUD

| Entidad | Crear | Consultar | Actualizar | Eliminar |
|---|---|---|---|---|
| Profesor | Sí | Sí | Sí | Sí |
| Aprendiz | Sí | Sí | Sí | Sí |
| Curso | Sí | Sí | Sí | Sí |
| Inscripción | Sí | Sí | Sí | Sí |
| Calificación | Sí | Sí | Sí | Sí |

Las operaciones de eliminación se encuentran
condicionadas por las reglas de negocio y las
restricciones de integridad referencial.

### 21.5. Responsabilidades de los controladores

Los controladores incorporan operaciones para:

- Validar los identificadores de los recursos.
- Validar los campos recibidos.
- Consultar la existencia de los registros.
- Solicitar actualizaciones a GestionAcademica.
- Solicitar eliminaciones a GestionAcademica.
- Transformar conflictos en respuestas HTTP.
- Serializar los recursos actualizados.
- Generar respuestas JSON estandarizadas.

Los controladores no ejecutan directamente
instrucciones SQL.

### 21.6. Flujo de eliminación

```mermaid
flowchart TD
    A[Solicitud DELETE] --> B[Servidor HTTP]
    B --> C[Enrutador]
    C --> D[Controlador]
    D --> E[GestionAcademica]
    E --> F[Repositorio MySQL]
    F --> G{Eliminación permitida}
    G -->|Sí| H[Eliminar registro]
    H --> I[Commit]
    I --> J[HTTP 200]
    G -->|No existe| K[HTTP 404]
    G -->|Conflicto| L[HTTP 409]
```

### 21.7. Integridad de las eliminaciones

| Entidad | Restricción |
|---|---|
| Profesor | No puede tener cursos asignados. |
| Aprendiz | No puede tener inscripciones asociadas. |
| Curso | No puede tener inscripciones asociadas. |
| Inscripción | Debe estar activa y no tener calificaciones. |
| Calificación | Debe pertenecer a una inscripción activa. |

La eliminación de un rol de profesor o aprendiz
debe conservar el registro personal cuando existe
otro rol asociado a la misma persona.

No se utilizan eliminaciones en cascada para
borrar automáticamente registros académicos.

### 21.8. Manejo de respuestas HTTP

| Código | Aplicación en el CRUD |
|---:|---|
| 200 | Consulta, actualización o eliminación exitosa. |
| 201 | Creación exitosa. |
| 400 | Solicitud incorrecta. |
| 404 | Recurso inexistente. |
| 405 | Método no permitido. |
| 409 | Conflicto de integridad o regla de negocio. |
| 422 | Datos de entrada inválidos. |
| 500 | Error interno. |
| 503 | Servicio de base de datos no disponible. |

Las eliminaciones exitosas retornan HTTP 200
con una respuesta JSON.

### 21.9. Transacciones y concurrencia

La capa de persistencia utiliza transacciones
para confirmar o revertir operaciones.

Determinadas operaciones utilizan bloqueos
SELECT FOR UPDATE para proteger registros
relacionados durante las modificaciones.

El mecanismo de reintentos limitados permite
gestionar determinados interbloqueos de MySQL.

Las pruebas de concurrencia desarrolladas
durante la fase 5 complementan la validación
de la arquitectura.

No se garantiza la ausencia de todas las
posibles condiciones de carrera.

### 21.10. Aplicación de los principios SOLID

- SRP: cada componente conserva responsabilidades
  específicas dentro de la arquitectura.
- OCP: el enrutador permite incorporar nuevas rutas.
- LSP: los gestores y repositorios implementan
  contratos de gestión compatibles.
- ISP: los contratos se encuentran separados
  según las entidades académicas.
- DIP: GestionAcademica depende de abstracciones
  y no directamente de MySQL.

### 21.11. Limitaciones vigentes

La ausencia de endpoints DELETE descrita en
las secciones originales corresponde a la
implementación inicial de la fase 4.

Esta limitación fue superada mediante la
ampliación CRUD.

Se conservan las siguientes limitaciones:

- Ausencia de autenticación.
- Ausencia de autorización por roles.
- Ausencia de HTTPS.
- Ausencia de paginación.
- Ausencia de limitación de solicitudes por cliente.
- Alcance académico y local.

### 21.12. Resultados posteriores

| Indicador | Resultado |
|---|---:|
| Controladores | 6 |
| Endpoints | 43 |
| Entidades con CRUD | 5 |
| Pruebas automatizadas | 723 |
| Fallos reportados | 0 |

### 21.13. Conclusión de la actualización

La ampliación CRUD permite gestionar el ciclo
de vida de los principales recursos académicos
mediante solicitudes HTTP.

La arquitectura conserva la separación de
responsabilidades, la programación orientada
a objetos, los principios SOLID y la persistencia
mediante MySQL.