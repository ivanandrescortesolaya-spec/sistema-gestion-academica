# Arquitectura del sistema

## 1. Objetivo y alcance

Presentar la arquitectura comprobada del sistema y su modelo relacional integrado.

## 2. Requisitos o conceptos previos

La solución combina consola y API como entradas, una fachada de aplicación, contratos de gestión y dos familias de implementaciones: gestores en memoria y repositorios MySQL.

## 3. Desarrollo paso a paso

```mermaid
flowchart TD
    U[Usuario] --> CLI[Consola main.py]
    C[Cliente HTTP] --> API[API REST]
    API --> CTRL[Controladores]
    CLI --> GA[GestionAcademica]
    CTRL --> GA
    GA --> CONTRACT[Contratos Protocol de gestión]
    CONTRACT --> MEM[Gestores en memoria]
    CONTRACT --> REP[Repositorios MySQL]
    REP --> CON[ConexionMySQL]
    CON --> DB[(MySQL 8.4)]
```

La consola y los controladores invocan la misma fachada. En modo integrado, la fábrica inyecta repositorios; en pruebas unitarias o escenarios aislados pueden inyectarse gestores en memoria. Los controladores no ejecutan SQL. Repositorios realizan transacciones y conexiones mediante `ConexionMySQL`.

### Modelo relacional

| Tabla | Clave principal | Relaciones y restricciones principales |
|---|---|---|
| `persona` | `id_persona` | `documento` único; checks de documento numérico, nombre no vacío y edad no negativa. |
| `profesor` | `id_persona` | FK a persona con RESTRICT; `codigo` único y positivo. |
| `aprendiz` | `id_persona` | FK a persona con RESTRICT; contacto obligatorio. |
| `modalidad` | `id_modalidad` | `nombre` único y no vacío. |
| `curso` | `id_curso` | código único; FK obligatoria a modalidad y opcional a profesor; duración positiva. |
| `inscripcion` | `id_inscripcion` | código único; FKs a aprendiz y curso; combinación aprendiz-curso única; estado enumerado. |
| `calificacion` | `id_calificacion` | código único; FK a inscripción; nota decimal entre 0 y 5. |

Cardinalidades verificadas en `database/schema.sql`: una persona tiene cero o un registro en cada rol (profesor/aprendiz); una modalidad clasifica cero o muchos cursos; un profesor puede orientar cero o muchos cursos y cada curso tiene cero o un profesor; aprendiz y curso tienen cero o muchas inscripciones, cada inscripción corresponde a uno de cada uno; inscripción contiene cero o muchas calificaciones. Las FKs usan `ON DELETE RESTRICT ON UPDATE RESTRICT`; las tablas usan InnoDB.

## 4. Ejemplos y evidencias

El diagrama entidad-relación y modelos conceptuales previos están en [modelo entidad-relación fase 01](../fase-01/modelo-entidad-relacion.md) y [modelo relacional fase 01](../fase-01/modelo-relacional.md). La estructura física verificable está en [schema.sql](../../database/schema.sql).

## 5. Validación y limitaciones

El esquema físico es fuente de verdad para claves y restricciones descritas aquí. El modelo representa relaciones principales; no describe índices auxiliares en su totalidad.

## 6. Referencias internas

[Fábrica](../../persistencia/fabrica.py), [fachada](../../gestion_academica.py), [persistencia fase 03](../fase-03/arquitectura-persistencia.md), [schema](../../database/schema.sql).
