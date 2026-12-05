
# Conclusiones finales del proyecto

> Las conclusiones de las secciones 1 a 17 conservan los resultados de la fase 06. La [sección 18](#18-incorporación-del-cliente-de-consola-django) recoge el alcance de la etapa con Django.

## 1. Introducción

El proyecto Sistema de Gestión Académica tuvo como propósito evolucionar una aplicación de consola desarrollada en Python hacia una solución con persistencia relacional y una API REST, conservando las reglas académicas y los principios de programación orientada a objetos.

El desarrollo se organizó progresivamente en seis fases.

## 2. Cumplimiento de las fases

| Fase | Resultado |
|---|---|
| 01. Análisis y diseño | Modelo conceptual, relacional y reglas de negocio |
| 02. Base de datos | Implementación MySQL y restricciones de integridad |
| 03. Persistencia | Integración Python con repositorios MySQL |
| 04. API REST | Implementación de servicios HTTP |
| 05. Pruebas | Validación automatizada e integración |
| 06. Documentación | Consolidación de manuales y evidencias |

## 3. Resultados obtenidos

El sistema permite administrar:

- Profesores.
- Aprendices.
- Cursos.
- Inscripciones.
- Calificaciones.
- Reportes académicos.

Las cinco entidades académicas principales disponen de operaciones CRUD completas, sujetas a las restricciones correspondientes.

## 4. Evolución del almacenamiento

La aplicación inicial utilizaba colecciones en memoria.

La incorporación de MySQL permitió almacenar y recuperar información permanentemente, manteniendo las operaciones académicas y estableciendo restricciones de integridad relacional.

La separación entre gestores y repositorios facilitó la migración progresiva.

## 5. Resultados de la base de datos

Se implementaron siete tablas:

- persona
- profesor
- aprendiz
- modalidad
- curso
- inscripcion
- calificacion

El modelo permite representar las relaciones académicas mediante claves primarias, claves foráneas y restricciones.

La relación muchos a muchos entre aprendices y cursos se administra mediante las inscripciones.

## 6. Resultados de la API REST

La API fue implementada mediante la biblioteca estándar de Python.

Se dispone de 43 endpoints:

| Método | Cantidad |
|---|---:|
| GET | 26 |
| POST | 5 |
| PUT | 5 |
| PATCH | 2 |
| DELETE | 5 |
| Total | 43 |

La API permite realizar operaciones CRUD, consultas relacionadas, reportes y verificación de disponibilidad HTTP.

## 7. Aplicación de POO

Durante el desarrollo se conservaron los cuatro pilares:

- Encapsulamiento.
- Abstracción.
- Herencia.
- Polimorfismo.

La clase Persona y sus especializaciones permiten reutilizar comportamientos comunes.

Las validaciones protegen el estado de las entidades y las implementaciones alternativas permiten reutilizar contratos de gestión.

## 8. Aplicación de SOLID

La separación entre entidades, gestores, repositorios, controladores y fachada proporciona evidencias de aplicación de los principios SOLID.

La inyección de dependencias permitió desacoplar la coordinación académica de las implementaciones concretas de almacenamiento.

Estos principios orientaron las decisiones de diseño y facilitaron la evolución del sistema.

## 9. Validación automatizada

La cantidad de pruebas evolucionó durante el desarrollo:

```mermaid
flowchart LR
    A[182 pruebas iniciales] --> B[587 pruebas]
    B --> C[723 pruebas CRUD]
    C --> D[723 pruebas finales aprobadas]
```

La validación integral realizada el 3 de diciembre de 2026 obtuvo:

| Indicador | Resultado |
|---|---:|
| Pruebas ejecutadas | 723 |
| Pruebas aprobadas | 723 |
| Fallos | 0 |
| Omisiones | 0 |
| Tiempo | 26.409 segundos |
| Aprobación | 100 % |

La ejecución utilizó MySQL habilitado y una base de datos de pruebas independiente.

## 10. Integridad y seguridad

El sistema incorpora:

- Validación de entradas.
- Restricciones de integridad referencial.
- Transacciones.
- Consultas parametrizadas.
- Usuarios MySQL limitados.
- Credenciales mediante variables de entorno.
- Separación entre ambientes.
- Manejo controlado de excepciones.

Estas medidas contribuyen a proteger la consistencia de los datos dentro del alcance académico.

## 11. Trabajo colaborativo

El desarrollo se organizó mediante Git y GitHub, utilizando ramas de trabajo, commits y pull requests.

La integración progresiva permitió conservar el historial de contribuciones y revisar las funcionalidades antes de incorporarlas a la rama de desarrollo.

La documentación final complementa el trabajo realizado durante las fases anteriores.

## 12. Aprendizajes obtenidos

Durante el desarrollo se fortalecieron conocimientos relacionados con:

- Programación orientada a objetos.
- Principios SOLID.
- Diseño de bases de datos.
- Normalización.
- SQL.
- Integridad referencial.
- Persistencia Python.
- Transacciones.
- Comunicación HTTP.
- Diseño REST.
- Validación de datos.
- Pruebas automatizadas.
- Docker.
- Control de versiones.
- Documentación técnica.
- Trabajo colaborativo.

## 13. Dificultades abordadas

Entre los aspectos técnicos abordados durante el desarrollo se encuentran:

- Separación de ambientes.
- Integración de Python con MySQL.
- Conservación de reglas de negocio durante la migración.
- Prevención de registros duplicados.
- Manejo de errores HTTP.
- Restricciones de eliminación.
- Conservación de roles compartidos.
- Manejo de concurrencia e interbloqueos.
- Integración de operaciones CRUD.
- Actualización de documentación.

## 14. Limitaciones actuales

El sistema está orientado a un entorno académico y local.

No dispone actualmente de autenticación HTTP, autorización por roles, HTTPS ni interfaz gráfica.

Tampoco se cuenta con una medición formal de cobertura de código o rendimiento bajo cargas elevadas.

Los resultados de pruebas respaldan los escenarios ejecutados, pero no garantizan la ausencia absoluta de defectos.

## 15. Mejoras futuras

- Incorporar autenticación y autorización.
- Implementar una interfaz gráfica.
- Incorporar HTTPS.
- Implementar paginación.
- Automatizar integración continua.
- Medir cobertura de código.
- Realizar pruebas de rendimiento.
- Ampliar auditoría y observabilidad.
- Implementar estrategias de respaldo y recuperación.

## 16. Conclusión general

El Sistema de Gestión Académica evolucionó desde una aplicación de consola con almacenamiento temporal hacia una solución modular con persistencia MySQL y una API REST.

La implementación conserva las funcionalidades académicas principales, incorpora operaciones CRUD completas y mantiene una separación entre las capas de presentación, aplicación, dominio y persistencia.

La validación integral de 723 pruebas aprobadas, sin fallos ni omisiones, proporciona evidencia del funcionamiento de los escenarios evaluados.

La documentación consolidada facilita la instalación, utilización, mantenimiento y sustentación académica del proyecto.

## 17. Referencias finales

- [README principal](../../README.md)
- [Manual de instalación](manual-instalacion.md)
- [Manual de usuario](manual-usuario.md)
- [Manual técnico](manual-tecnico.md)
- [Arquitectura del sistema](arquitectura-sistema.md)
- [Principios POO y SOLID](principios-poo-solid.md)
- [Manual API REST](manual-api-rest.md)
- [Resultados de pruebas](resultados-pruebas.md)

## 18. Incorporación del cliente de consola Django

La tercera etapa incorpora un cliente interactivo por HTTP que utiliza las operaciones de Django REST Framework y comparte con Swagger los datos guardados en MySQL. La auditoría recorrió los menús sin cambios en modelos, migraciones, reglas de negocio ni contratos REST. La [evidencia de pruebas](resultados-pruebas.md#23-auditoría-de-django-y-del-cliente-de-consola) registra sus resultados y las comprobaciones de reinicio en un entorno aislado.

La paginación queda como limitación conocida. Los listados y selectores muestran todos los registros que devuelve la API.
