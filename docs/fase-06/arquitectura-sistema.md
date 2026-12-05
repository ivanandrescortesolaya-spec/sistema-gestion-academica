
# Arquitectura final del sistema

> Los diagramas de las secciones 1 a 18 corresponden a las etapas anteriores. La [sección 19](#19-integración-de-django-con-la-consola-y-swagger) agrega el flujo de Django y sus clientes HTTP.

## 1. Introducción

El Sistema de Gestión Académica evolucionó desde una aplicación de consola con almacenamiento temporal hasta una arquitectura modular con persistencia MySQL y una API REST.

La arquitectura conserva los principios de programación orientada a objetos y la separación de responsabilidades.

## 2. Objetivos arquitectónicos

- Centralizar las reglas de negocio.
- Separar presentación y persistencia.
- Reutilizar las operaciones académicas.
- Facilitar el mantenimiento.
- Permitir implementaciones alternativas de almacenamiento.
- Proteger la integridad de los datos.
- Facilitar las pruebas automatizadas.

## 3. Arquitectura general

```mermaid
flowchart TD
    U[Usuario de consola] --> CLI[main.py]
    C[Cliente HTTP] --> API[API REST]
    API --> CT[Controladores]
    CLI --> GA[GestionAcademica]
    CT --> GA

    GA --> P[Contratos de gestión]

    P --> M[Gestores en memoria]
    P --> R[Repositorios MySQL]

    R --> CM[ConexionMySQL]
    CM --> DB[(MySQL 8.4)]
```

La consola y la API REST utilizan la misma fachada de aplicación.

Los gestores en memoria permiten ejecutar pruebas y utilizar implementaciones alternativas sin depender directamente de MySQL.

## 4. Arquitectura por capas

### 4.1. Presentación

Responsable de recibir datos del usuario y presentar resultados mediante los menús de consola.

### 4.2. Comunicación HTTP

Responsable de procesar solicitudes, resolver rutas, validar datos y generar respuestas JSON.

### 4.3. Aplicación

GestionAcademica coordina las operaciones entre los módulos y verifica las relaciones académicas.

### 4.4. Dominio

Contiene las entidades, atributos, comportamientos y reglas académicas.

### 4.5. Persistencia

Implementa el almacenamiento permanente mediante repositorios y conexiones MySQL.

### 4.6. Infraestructura

Administra la configuración del contenedor, variables de entorno y disponibilidad de la base de datos.

## 5. Diagrama conceptual de clases

```mermaid
classDiagram
    class Persona {
        <<abstract>>
        nombre
        documento
        edad
    }

    class Profesor {
        profesion
        codigo
        especialidad
    }

    class Aprendiz {
        telefono
        correo
        direccion
    }

    class Curso {
        codigo
        nombre
        descripcion
        duracion_horas
        modalidad
    }

    class Inscripcion {
        codigo
        fecha
        estado
    }

    class Calificacion {
        codigo
        nota
        fecha
    }

    Persona <|-- Profesor
    Persona <|-- Aprendiz
    Profesor "0..1" -- "0..*" Curso
    Aprendiz "1" -- "0..*" Inscripcion
    Curso "1" -- "0..*" Inscripcion
    Inscripcion "1" -- "0..*" Calificacion
```

El diagrama representa las relaciones conceptuales principales y no pretende enumerar todos los métodos de las clases.

## 6. Modelo entidad-relación

```mermaid
erDiagram
    PERSONA ||--o| PROFESOR : posee
    PERSONA ||--o| APRENDIZ : posee
    PROFESOR o|--o{ CURSO : imparte
    MODALIDAD ||--o{ CURSO : clasifica
    APRENDIZ ||--o{ INSCRIPCION : realiza
    CURSO ||--o{ INSCRIPCION : recibe
    INSCRIPCION ||--o{ CALIFICACION : contiene
```

La relación muchos a muchos entre aprendices y cursos se resuelve mediante la entidad Inscripcion.

## 7. Componentes del modelo relacional

| Tabla | Responsabilidad |
|---|---|
| persona | Datos personales compartidos |
| profesor | Datos profesionales |
| aprendiz | Datos de contacto |
| modalidad | Catálogo académico |
| curso | Información de cursos |
| inscripcion | Relación aprendiz-curso |
| calificacion | Notas académicas |

El diseño detallado de atributos, claves y restricciones se encuentra en la documentación de las fases 01 y 02.

## 8. Arquitectura de persistencia

```mermaid
flowchart TD
    G[GestionAcademica] --> I[Protocolos de gestión]

    I --> RP[RepositorioProfesores]
    I --> RA[RepositorioAprendices]
    I --> RC[RepositorioCursos]
    I --> RI[RepositorioInscripciones]
    I --> RN[RepositorioCalificaciones]

    RP --> C[ConexionMySQL]
    RA --> C
    RC --> C
    RI --> C
    RN --> C

    C --> DB[(MySQL)]
```

La inyección de dependencias permite seleccionar las implementaciones concretas utilizadas por la fachada.

## 9. Arquitectura REST

```mermaid
flowchart LR
    A[Cliente HTTP] --> B[Servidor HTTP]
    B --> C[Enrutador]
    C --> D[Controladores]
    D --> E[GestionAcademica]
    E --> F[Repositorios]
    F --> G[(MySQL)]
```

La API utiliza JSON como formato de intercambio de información y códigos HTTP para comunicar los resultados.

## 10. Arquitectura de despliegue

```mermaid
flowchart TD
    U[Usuario local] --> CLI[Consola Python]
    H[Cliente HTTP local] --> API[API REST puerto 8000]

    CLI --> P[Persistencia Python]
    API --> P

    subgraph Docker
        M[academic-mysql]
        V[(Volumen persistente)]
        M --> V
    end

    P -->|127.0.0.1:3307| M
```

MySQL utiliza el puerto interno 3306 y se publica localmente mediante el puerto 3307 en el entorno validado.

## 11. Separación de ambientes

```mermaid
flowchart TD
    A[Aplicación normal] --> B[(Base principal)]
    C[Suite automatizada] --> D[(Base de pruebas)]

    B --> E[academic_user]
    D --> F[academic_test_user]
```

La separación utiliza bases y usuarios diferentes para reducir el riesgo de modificar información académica real durante las pruebas.

## 12. Integridad de datos

La arquitectura protege la consistencia mediante:

- Validaciones de dominio.
- Validaciones de entrada HTTP.
- Consultas parametrizadas.
- Restricciones de unicidad.
- Claves foráneas.
- Transacciones.
- Rollback.
- Bloqueos y reintentos en operaciones contempladas.

## 13. Operaciones CRUD

Las cinco entidades académicas principales cuentan con operaciones de creación, consulta, actualización y eliminación.

Persona funciona como entidad compartida y Modalidad como catálogo.

La eliminación de registros está condicionada por sus relaciones y estados.

## 14. Decisiones arquitectónicas

| Decisión | Justificación |
|---|---|
| Arquitectura modular | Separar responsabilidades |
| Fachada académica | Centralizar coordinación |
| Protocolos | Reducir dependencia de implementaciones concretas |
| Repositorios | Encapsular persistencia |
| MySQL | Garantizar almacenamiento relacional |
| Docker | Facilitar reproducción del entorno |
| HTTP estándar | Implementar directamente los mecanismos REST |
| Base de pruebas separada | Proteger información principal |

## 15. Atributos de calidad

### Mantenibilidad

La separación modular facilita localizar y modificar responsabilidades específicas.

### Testabilidad

Los contratos permiten utilizar implementaciones alternativas y ejecutar pruebas independientes.

### Integridad

Las reglas de negocio y restricciones relacionales protegen la coherencia de los registros.

### Extensibilidad

La arquitectura permite incorporar nuevas interfaces y funcionalidades, aunque algunas ampliaciones pueden requerir cambios coordinados en los contratos.

### Seguridad

Se utilizan credenciales privadas, usuarios limitados y validaciones de entrada.

## 16. Limitaciones arquitectónicas

- Despliegue orientado a un entorno local.
- Ausencia de autenticación y autorización HTTP.
- Ausencia de HTTPS.
- Sin escalamiento distribuido validado.
- Sin mediciones formales de rendimiento bajo carga.
- Sin interfaz gráfica implementada.

## 17. Validación de la arquitectura

La suite completa ejecutada el 3 de diciembre de 2026 obtuvo 723 pruebas aprobadas con MySQL habilitado.

Los resultados respaldan la integración de los componentes y escenarios evaluados, sin constituir una certificación absoluta de calidad arquitectónica.

## 18. Referencias

- [Modelo entidad-relación](../fase-01/modelo-entidad-relacion.md)
- [Modelo relacional](../fase-01/modelo-relacional.md)
- [Arquitectura de persistencia](../fase-03/arquitectura-persistencia.md)
- [Arquitectura API](../fase-04/arquitectura-api.md)
- [Manual técnico](manual-tecnico.md)
- [Principios POO y SOLID](principios-poo-solid.md)
- [Resultados de pruebas](resultados-pruebas.md)

## 19. Integración de Django con la consola y Swagger

```mermaid
flowchart LR
    C[Cliente de consola] -->|HTTP y JSON| A[API REST Django]
    W[Swagger UI] -->|HTTP y JSON| A
    A --> V[Serializers y servicios]
    V --> O[Django ORM]
    O --> M[(MySQL academic_django)]
    M --- D[Volumen academic_django_data]
```

Swagger UI y la consola consumen el contrato de `/api/v1`. Las vistas coordinan el procesamiento. Los serializers validan y representan datos, los servicios concentran reglas compartidas y el ORM ejecuta la persistencia. Algunas consultas de lectura y reportes usan el ORM desde las vistas. Ambos clientes reciben las respuestas de la misma API. La consola carece de acceso directo a MySQL y no replica las reglas de negocio.

El contenedor de Django publica MySQL en el puerto `3308`. El servidor sin framework conserva su instancia separada en el puerto `3307`. El [manual técnico](manual-tecnico.md#22-componentes-del-cliente-de-consola-django) detalla los componentes nuevos. El [MER de Django](../entidad%20relacion/MER_Gestion_Academica_Django.drawio) se conserva como referencia del modelo.
