
# Aplicación de los principios POO y SOLID

> Las secciones 1 a 12 describen el diseño original. La [sección 13](#13-aplicación-de-los-principios-en-el-cliente-django) agrega ejemplos observados en el cliente HTTP.

## 1. Introducción

El Sistema de Gestión Académica utiliza programación orientada a objetos y principios SOLID para organizar el dominio, separar responsabilidades y facilitar la evolución desde almacenamiento en memoria hacia persistencia MySQL y comunicación REST.

## 2. Programación orientada a objetos

### 2.1. Encapsulamiento

El encapsulamiento protege el estado interno de los objetos mediante atributos privados, propiedades y métodos de validación.

Ejemplos dentro del sistema:

- Validación de documentos.
- Validación de nombres.
- Protección de identificadores.
- Validación de duración de cursos.
- Protección del estado de las inscripciones.
- Validación del rango de calificaciones.

Beneficios:

- Protección de la información.
- Control de modificaciones.
- Reducción de estados inválidos.

### 2.2. Abstracción

La clase abstracta Persona representa las características comunes de profesores y aprendices.

Los protocolos de gestión definen las operaciones requeridas sin imponer una implementación concreta de almacenamiento.

```mermaid
classDiagram
    class Persona {
        <<abstract>>
    }

    class Profesor
    class Aprendiz

    Persona <|-- Profesor
    Persona <|-- Aprendiz
```

### 2.3. Herencia

Profesor y Aprendiz heredan las características comunes de Persona.

Esto permite reutilizar atributos y comportamientos relacionados con la información personal.

La herencia evita duplicar innecesariamente las responsabilidades comunes.

### 2.4. Polimorfismo

Las clases Profesor y Aprendiz proporcionan comportamientos específicos para operaciones como mostrar información y obtener el rol correspondiente.

También existe polimorfismo mediante las implementaciones alternativas de los contratos de gestión.

La fachada puede trabajar con gestores en memoria o repositorios MySQL.

## 3. Resumen de los pilares POO

| Pilar | Aplicación |
|---|---|
| Encapsulamiento | Atributos privados y validaciones |
| Abstracción | Persona y protocolos |
| Herencia | Profesor y Aprendiz |
| Polimorfismo | Comportamientos específicos e implementaciones alternativas |

## 4. Principios SOLID

### 4.1. SRP: principio de responsabilidad única

Cada componente debe concentrarse en una responsabilidad principal.

| Componente | Responsabilidad |
|---|---|
| Entidades | Representar información del dominio |
| Gestores | Administrar operaciones en memoria |
| Repositorios | Administrar persistencia |
| Controladores | Procesar operaciones REST |
| Enrutador | Resolver rutas |
| Serializadores | Transformar entidades |
| ConexionMySQL | Administrar conexiones y transacciones |
| GestionAcademica | Coordinar operaciones académicas |

La separación facilita el mantenimiento y reduce la mezcla de responsabilidades.

### 4.2. OCP: principio abierto/cerrado

Los componentes deben permitir extensiones evitando modificaciones innecesarias del código existente.

El sistema permite incorporar implementaciones alternativas de almacenamiento mediante los contratos de gestión.

Las pruebas de extensión de modalidades también verifican escenarios relacionados con este principio.

La incorporación de nuevas operaciones CRUD puede requerir modificar contratos y componentes relacionados, por lo que el principio se aplica como orientación de diseño y no como una prohibición absoluta de cambios.

### 4.3. LSP: principio de sustitución de Liskov

Las implementaciones derivadas deben poder sustituir a sus abstracciones respetando los contratos esperados.

Profesor y Aprendiz pueden utilizarse mediante la abstracción Persona en operaciones compatibles.

Los gestores y repositorios deben conservar el comportamiento esperado por sus protocolos.

La sustitución requiere mantener las reglas de negocio, resultados y condiciones establecidas.

### 4.4. ISP: principio de segregación de interfaces

Los clientes no deben depender de operaciones que no necesitan.

El sistema dispone de contratos separados:

- IGestionProfesores.
- IGestionAprendices.
- IGestionCursos.
- IGestionInscripciones.
- IGestionCalificaciones.

Cada contrato concentra las operaciones correspondientes a su módulo.

### 4.5. DIP: principio de inversión de dependencias

Los componentes de alto nivel deben depender de abstracciones y no directamente de implementaciones concretas.

GestionAcademica recibe sus dependencias mediante contratos de gestión.

```mermaid
flowchart TD
    G[GestionAcademica] --> I[Protocolos]
    M[Gestores en memoria] -. Implementan .-> I
    R[Repositorios MySQL] -. Implementan .-> I
```

La fábrica de persistencia construye la fachada con los repositorios concretos.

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

## 5. Matriz de aplicación SOLID

| Principio | Evidencia arquitectónica |
|---|---|
| SRP | Separación de entidades, repositorios y controladores |
| OCP | Implementaciones alternativas y extensión de modalidades |
| LSP | Sustitución de implementaciones compatibles |
| ISP | Cinco contratos de gestión independientes |
| DIP | Inyección de dependencias en GestionAcademica |

## 6. Patrones de diseño utilizados

### 6.1. Fachada

GestionAcademica proporciona un punto central de acceso a las operaciones académicas.

### 6.2. Repositorio

Los repositorios encapsulan las operaciones de almacenamiento y recuperación de entidades.

### 6.3. Fábrica

La función crear_sistema_mysql construye y configura los componentes necesarios para utilizar MySQL.

### 6.4. Inyección de dependencias

Permite proporcionar implementaciones concretas a la fachada sin acoplarla directamente a una única estrategia de almacenamiento.

## 7. Aplicación durante la migración

### Etapa inicial

- Entidades orientadas a objetos.
- Gestores en memoria.
- Interfaz de consola.
- Contratos de gestión.

### Etapa de persistencia

- Repositorios MySQL.
- Configuración de conexión.
- Transacciones.
- Conservación de las operaciones académicas.

### Etapa REST

- Controladores.
- Enrutador.
- Validaciones HTTP.
- Serializadores.
- Respuestas JSON.
- Reutilización de GestionAcademica.

### Etapa CRUD completo

- Ampliación de contratos.
- Actualización de gestores y repositorios.
- Integración con consola y API.
- Nuevas pruebas de integridad y comportamiento.

## 8. Beneficios obtenidos

- Reutilización de componentes.
- Separación de responsabilidades.
- Facilidad para realizar pruebas.
- Menor dependencia directa entre capas.
- Organización del código.
- Mayor facilidad de mantenimiento.
- Evolución progresiva del sistema.

## 9. Evidencias de pruebas

La suite contiene escenarios relacionados con:

- Herencia de Profesor y Aprendiz.
- Clase abstracta Persona.
- Comportamientos polimórficos.
- Extensión de modalidades.
- Sustitución de clases compatibles.
- Implementaciones alternativas de almacenamiento.
- Segregación de interfaces.
- Inyección de dependencias.

La validación integral del 3 de diciembre de 2026 obtuvo 723 pruebas aprobadas.

## 10. Alcance de la evaluación

Los principios POO y SOLID se utilizan como criterios de diseño.

La existencia de clases, protocolos y pruebas permite identificar evidencias concretas de su aplicación, pero no demuestra automáticamente que todos los componentes cumplan perfectamente cada principio.

La evaluación debe considerar también las responsabilidades, dependencias y comportamiento del código.

## 11. Conclusiones

La aplicación de POO y SOLID facilitó la evolución del Sistema de Gestión Académica hacia una solución con persistencia relacional y comunicación REST.

La separación entre dominio, aplicación, contratos y persistencia permitió conservar y ampliar las funcionalidades académicas durante el proceso de migración.

## 12. Referencias

- [Arquitectura del sistema](arquitectura-sistema.md)
- [Manual técnico](manual-tecnico.md)
- [Análisis del aplicativo](../fase-01/analisis-aplicativo.md)
- [Arquitectura de persistencia](../fase-03/arquitectura-persistencia.md)
- [Resultados de pruebas](resultados-pruebas.md)

## 13. Aplicación de los principios en el cliente Django

- **Responsabilidad única.** El catálogo declara las opciones, los formularios preparan las entradas, el cliente HTTP maneja solicitudes y respuestas y la terminal presenta los resultados.
- **Extensión del menú.** Una acción puede agregarse al catálogo cuando encaja en los flujos genéricos existentes. El servidor sigue siendo la fuente del contrato y de las restricciones académicas.
- **Dependencias sustituibles.** `ConsolaAcademica` recibe el cliente y la terminal. `ClienteHTTP` permite inyectar la función que abre una conexión. Las pruebas unitarias usan respuestas simuladas y entradas controladas. La prueba de integración utiliza el mismo cliente contra un servidor Django real.

Los enlaces a los archivos y sus responsabilidades están en el [manual técnico](manual-tecnico.md#22-componentes-del-cliente-de-consola-django).
