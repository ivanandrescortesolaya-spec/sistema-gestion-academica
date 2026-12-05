
# Manual técnico del Sistema de Gestión Académica

> Las secciones 1 a 21 describen la implementación original. La [sección 22](#22-componentes-del-cliente-de-consola-django) documenta el cliente HTTP incorporado a Django.

## 1. Introducción

Este documento describe la implementación técnica del Sistema de Gestión Académica, su organización modular, mecanismos de persistencia, contratos, componentes HTTP, reglas de negocio y estrategias de validación.

## 2. Tecnologías utilizadas

| Tecnología | Responsabilidad |
|---|---|
| Python | Implementación de la aplicación |
| MySQL 8.4 | Persistencia relacional |
| Docker | Administración del contenedor MySQL |
| Docker Compose | Configuración de infraestructura |
| mysql-connector-python | Conexión con MySQL |
| python-dotenv | Carga de variables de entorno |
| http.server | Implementación del servidor HTTP |
| unittest | Pruebas automatizadas |
| Git y GitHub | Control de versiones |
| Mermaid | Diagramas técnicos |

## 3. Organización del código

```text
sistema-gestion-academica/
├── api/
│   └── controladores/
├── personas/
├── cursos/
├── inscripciones/
├── calificaciones/
├── persistencia/
│   └── repositorios/
├── database/
├── infra/
├── tests/
├── docs/
├── gestion_academica.py
├── main.py
├── main_api.py
└── requirements.txt
```

## 4. Capas del sistema

| Capa | Responsabilidad |
|---|---|
| Presentación | Interacción mediante consola |
| API REST | Recepción y respuesta de solicitudes HTTP |
| Aplicación | Coordinación de operaciones académicas |
| Dominio | Entidades y reglas de negocio |
| Contratos | Definición de operaciones requeridas |
| Persistencia | Acceso a información almacenada |
| Infraestructura | Configuración de MySQL y Docker |

## 5. Entidades del dominio

### 5.1. Persona

Clase abstracta que centraliza los atributos personales compartidos por profesores y aprendices.

### 5.2. Profesor

Extiende Persona e incorpora información profesional, código y especialidad.

### 5.3. Aprendiz

Extiende Persona e incorpora teléfono, correo y dirección.

### 5.4. Curso

Representa una actividad académica con código, nombre, descripción, duración, modalidad y profesor asociado.

### 5.5. Inscripcion

Representa la relación entre un aprendiz y un curso.

Administra el código, fecha y estado de la inscripción.

### 5.6. Calificacion

Representa una nota académica asociada a una inscripción.

## 6. Fachada de aplicación

La clase `GestionAcademica` centraliza la coordinación entre los diferentes módulos.

Sus responsabilidades incluyen:

- Registrar y consultar entidades.
- Coordinar operaciones CRUD.
- Validar relaciones entre registros.
- Gestionar asignaciones de profesores.
- Administrar inscripciones.
- Coordinar calificaciones y promedios.
- Generar reportes académicos.

La fachada permite que la consola y los controladores REST utilicen las mismas operaciones de aplicación.

## 7. Contratos de gestión

El sistema utiliza protocolos para definir las operaciones requeridas por cada módulo.

| Contrato | Responsabilidad |
|---|---|
| IGestionProfesores | Gestión de profesores |
| IGestionAprendices | Gestión de aprendices |
| IGestionCursos | Gestión de cursos |
| IGestionInscripciones | Gestión de inscripciones |
| IGestionCalificaciones | Gestión de calificaciones |

Estos contratos permiten utilizar implementaciones en memoria o repositorios MySQL mediante inyección de dependencias.

## 8. Persistencia

### 8.1. Configuración

El archivo `persistencia/configuracion.py` administra la configuración de conexión y la separación entre la base principal y la base de pruebas.

### 8.2. Conexión

El componente de conexión administra:

- Apertura y cierre de conexiones.
- Ejecución de transacciones.
- Confirmación mediante commit.
- Reversión mediante rollback.
- Traducción de errores de MySQL.

### 8.3. Repositorios

| Repositorio | Entidad administrada |
|---|---|
| RepositorioProfesores | Profesor |
| RepositorioAprendices | Aprendiz |
| RepositorioCursos | Curso |
| RepositorioInscripciones | Inscripcion |
| RepositorioCalificaciones | Calificacion |

### 8.4. Fábrica de persistencia

La función `crear_sistema_mysql()` construye una instancia de GestionAcademica con los repositorios correspondientes.

Fragmento representativo de la implementación:

```python
return GestionAcademica(
    profesores=RepositorioProfesores(conexion),
    aprendices=RepositorioAprendices(conexion),
    cursos=RepositorioCursos(conexion),
    inscripciones=RepositorioInscripciones(conexion),
    calificaciones=RepositorioCalificaciones(conexion),
    entidades_persistidas=True,
)
```

## 9. Modelo relacional

La base de datos contiene siete tablas:

- persona
- profesor
- aprendiz
- modalidad
- curso
- inscripcion
- calificacion

El modelo utiliza claves primarias, claves foráneas, restricciones de unicidad y restricciones CHECK.

Las relaciones utilizan restricciones referenciales que impiden eliminar registros cuando existen dependencias incompatibles con la operación.

## 10. Transacciones

Las operaciones que requieren consistencia entre varios registros utilizan transacciones.

```mermaid
flowchart TD
    A[Iniciar transacción] --> B[Ejecutar operación]
    B --> C{Operación correcta}
    C -->|Sí| D[Commit]
    C -->|No| E[Rollback]
    D --> F[Cerrar conexión]
    E --> F
```

El sistema utiliza bloqueos y reintentos acotados en operaciones contempladas para reducir los problemas asociados a interbloqueos.

Estas medidas no constituyen una garantía absoluta de ausencia de problemas de concurrencia.

## 11. Implementación de la API REST

La API se implementa mediante la biblioteca estándar de Python, sin frameworks que automaticen la construcción de endpoints REST.

### 11.1. Componentes

| Archivo o directorio | Responsabilidad |
|---|---|
| api/rutas.py | Registro de endpoints |
| api/enrutador.py | Resolución de rutas |
| api/servidor.py | Procesamiento HTTP |
| api/controladores/ | Coordinación de solicitudes |
| api/validaciones.py | Validación de datos |
| api/serializadores.py | Conversión de entidades |
| api/respuestas.py | Construcción de respuestas |
| api/excepciones.py | Errores de la API |
| main_api.py | Inicio del servidor |

### 11.2. Flujo de solicitudes

```mermaid
sequenceDiagram
    participant C as Cliente
    participant S as Servidor HTTP
    participant E as Enrutador
    participant CT as Controlador
    participant G as GestionAcademica
    participant R as Repositorio
    participant DB as MySQL

    C->>S: Solicitud HTTP
    S->>E: Resolver ruta
    E->>CT: Ejecutar controlador
    CT->>G: Operación académica
    G->>R: Operación de persistencia
    R->>DB: Consulta SQL
    DB-->>R: Resultado
    R-->>G: Entidad o resultado
    G-->>CT: Resultado académico
    CT-->>S: Respuesta
    S-->>C: JSON y estado HTTP
```

## 12. Distribución de endpoints

| Método | Cantidad |
|---|---:|
| GET | 26 |
| POST | 5 |
| PUT | 5 |
| PATCH | 2 |
| DELETE | 5 |
| Total | 43 |

Consultar el [manual de la API REST](manual-api-rest.md).

## 13. Validaciones

El sistema valida:

- Campos obligatorios.
- Tipos de datos.
- Identificadores.
- Códigos duplicados.
- Modalidades permitidas.
- Estados de inscripción.
- Fechas.
- Rango de calificaciones.
- Relaciones entre entidades.
- Restricciones de eliminación.

Las validaciones se complementan con restricciones de integridad en MySQL.

## 14. Políticas de actualización

| Entidad | Datos modificables |
|---|---|
| Profesor | Datos personales y profesionales permitidos |
| Aprendiz | Datos personales y de contacto |
| Curso | Nombre, descripción, duración y modalidad |
| Inscripcion | Fecha y estado mediante operaciones correspondientes |
| Calificacion | Nota |

Los identificadores principales permanecen protegidos.

La asignación de profesores a cursos se realiza mediante una operación específica.

## 15. Políticas de eliminación

- Profesores: sin cursos asignados.
- Aprendices: sin inscripciones relacionadas.
- Cursos: sin inscripciones relacionadas.
- Inscripciones: activas y sin calificaciones relacionadas.
- Calificaciones: asociadas a inscripciones activas.

La eliminación de un rol de profesor o aprendiz no debe eliminar el otro rol de la misma persona.

## 16. Seguridad

Las medidas implementadas incluyen:

- Credenciales mediante variables de entorno.
- Usuarios MySQL con privilegios limitados.
- Separación de ambientes.
- Consultas parametrizadas.
- Validación de entradas.
- Restricciones referenciales.
- Manejo controlado de excepciones.
- Respuestas HTTP sin exposición innecesaria de detalles internos.
- Acceso local a los servicios.

La API todavía no incorpora autenticación, autorización ni HTTPS.

## 17. Estrategia de pruebas

El sistema cuenta con pruebas de:

- Entidades del dominio.
- Gestores en memoria.
- Fachada académica.
- Consola.
- Controladores REST.
- Enrutamiento.
- Validaciones.
- Serialización.
- Respuestas HTTP.
- Persistencia MySQL.
- Concurrencia.
- Operaciones CRUD.
- Integridad y manejo de errores.

## 18. Validación técnica final

| Indicador | Resultado |
|---|---|
| Fecha | 2026-12-03 |
| Commit base | 330e596 |
| Python | 3.14.4 |
| MySQL | 8.4 |
| Pruebas ejecutadas | 723 |
| Pruebas aprobadas | 723 |
| Fallos | 0 |
| Omisiones | 0 |
| Duración | 26.409 segundos |
| Código de salida | 0 |

## 19. Mantenimiento

Para incorporar una nueva funcionalidad se recomienda:

1. Identificar la entidad y regla de negocio.
2. Revisar el contrato correspondiente.
3. Implementar la operación de dominio.
4. Adaptar el repositorio cuando corresponda.
5. Integrar la operación en GestionAcademica.
6. Actualizar la consola y la API según el alcance.
7. Implementar pruebas.
8. Ejecutar la suite completa.
9. Actualizar la documentación.
10. Revisar los cambios antes de integrarlos.

## 20. Limitaciones y evolución

Como mejoras futuras se consideran:

- Autenticación y autorización.
- HTTPS.
- Paginación.
- Interfaz gráfica.
- Medición de cobertura.
- Pruebas de carga.
- Automatización de integración continua.
- Observabilidad y auditoría ampliada.

Estas funcionalidades no forman parte de la implementación validada actualmente.

## 21. Referencias

- [Arquitectura del sistema](arquitectura-sistema.md)
- [Principios POO y SOLID](principios-poo-solid.md)
- [Manual de instalación](manual-instalacion.md)
- [Manual API REST](manual-api-rest.md)
- [Resultados de pruebas](resultados-pruebas.md)
- [Arquitectura de persistencia](../fase-03/arquitectura-persistencia.md)
- [Arquitectura API](../fase-04/arquitectura-api.md)

## 22. Componentes del cliente de consola Django

| Archivo | Responsabilidad |
|---|---|
| [`cliente_consola.py`](../../django_api/cliente_consola.py) | Punto de entrada. Crea la configuración, el cliente HTTP y la terminal, e inicia la consola. |
| [`consola/__init__.py`](../../django_api/consola/__init__.py) | Define el paquete del cliente. |
| [`consola/catalogo.py`](../../django_api/consola/catalogo.py) | Declara menús, campos, referencias y operaciones como pares de método HTTP y ruta. |
| [`consola/configuracion.py`](../../django_api/consola/configuracion.py) | Lee argumentos y variables de entorno. Valida la URL base y el tiempo de espera. |
| [`consola/http.py`](../../django_api/consola/http.py) | Construye solicitudes JSON, interpreta las respuestas y conserva el estado HTTP y los detalles de error. |
| [`consola/errores.py`](../../django_api/consola/errores.py) | Define errores recuperables, respuestas inesperadas y cancelación de operaciones. |
| [`consola/formularios.py`](../../django_api/consola/formularios.py) | Lee los campos, convierte tipos, permite seleccionar referencias consultadas por HTTP y pide confirmación de borrado. |
| [`consola/menus.py`](../../django_api/consola/menus.py) | Coordina la navegación, los formularios, las solicitudes, la cancelación y la presentación. |
| [`consola/presentacion.py`](../../django_api/consola/presentacion.py) | Prepara tablas, valores decimales y mensajes para la terminal. |
| [`consola/tests/test_unidad.py`](../../django_api/consola/tests/test_unidad.py) | Prueba configuración, solicitudes y navegación con entradas y respuestas simuladas. |
| [`consola/tests/test_integracion.py`](../../django_api/consola/tests/test_integracion.py) | Recorre los menús mediante un servidor HTTP de Django y un esquema MySQL aislado, y compara las operaciones con OpenAPI. |

Las vistas de Django REST Framework coordinan las solicitudes y las transacciones. Los serializers validan entradas y definen las respuestas. Los servicios ejecutan las reglas compartidas y los cálculos académicos. Django ORM guarda y consulta los datos en MySQL. El cliente accede exclusivamente por HTTP. Sus comprobaciones de entrada preparan la solicitud y las reglas de negocio se mantienen en Django.

Consulta el [diagrama de integración](arquitectura-sistema.md#19-integración-de-django-con-la-consola-y-swagger) y la [evidencia de la auditoría](resultados-pruebas.md#23-auditoría-de-django-y-del-cliente-de-consola).
