
# Manual de usuario

> Los pasos de las secciones 1 a 21 corresponden a la consola original. Los números de menú de la consola Django se describen en la [sección 22](#22-uso-del-cliente-de-consola-django).

## 1. Introducción

El Sistema de Gestión Académica permite administrar profesores, aprendices, cursos, inscripciones, calificaciones y reportes académicos mediante una interfaz de consola.

La información se almacena permanentemente en MySQL, permitiendo recuperar los registros después de cerrar y volver a ejecutar la aplicación.

## 2. Objetivo

Orientar al usuario en la utilización de las funcionalidades del sistema, incluyendo las operaciones de registro, consulta, actualización y eliminación de información académica.

## 3. Requisitos previos

- Tener instalado Python.
- Contar con las dependencias del proyecto.
- Tener configurado el archivo `infra/.env`.
- Mantener el contenedor MySQL operativo.
- Haber completado el procedimiento del manual de instalación.

Consultar el [manual de instalación](manual-instalacion.md).

## 4. Inicio de la aplicación

Desde la raíz del proyecto:

```bash
source .vend/bin/activate

docker compose --env-file infra/.env \
    -f infra/docker-compose.yml up -d --wait

python main.py
```

## 5. Menú principal

```text
====================================
   SISTEMA DE GESTIÓN ACADÉMICA
====================================
1. Gestión de profesores
2. Gestión de aprendices
3. Gestión de cursos
4. Gestión de inscripciones
5. Gestión de calificaciones
6. Reportes académicos
0. Salir
```

El usuario debe ingresar el número correspondiente a la operación que desea realizar.

Dentro de cada submenú, la opción 0 permite regresar al menú principal.

## 6. Gestión de profesores

Este módulo permite administrar la información personal y profesional de los profesores.

### 6.1. Operaciones disponibles

| Opción | Operación |
|---:|---|
| 1 | Registrar profesor |
| 2 | Buscar profesor por documento |
| 3 | Listar profesores |
| 4 | Consultar cursos asignados |
| 5 | Consultar aprendices de sus cursos |
| 6 | Actualizar profesor |
| 7 | Eliminar profesor |
| 8 | Buscar profesor por código |
| 0 | Volver |

### 6.2. Registrar profesor

Seleccionar la opción de registro e ingresar los datos solicitados.

Ejemplo ficticio:

| Campo | Valor |
|---|---|
| Nombre | Carlos Pérez |
| Documento | 1000000001 |
| Edad | 35 |
| Profesión | Ingeniero de sistemas |
| Código | 101 |
| Especialidad | Programación |

El sistema valida los datos antes de almacenar el registro.

### 6.3. Consultar profesor

El profesor puede localizarse mediante su documento o código profesional.

También es posible consultar todos los profesores registrados, los cursos asignados y los aprendices relacionados con dichos cursos.

### 6.4. Actualizar profesor

Ingresar el documento del profesor y proporcionar los nuevos datos solicitados.

Se pueden modificar los datos personales y profesionales permitidos.

El documento permanece como identificador del registro.

### 6.5. Eliminar profesor

Seleccionar la operación de eliminación, ingresar el documento y confirmar la acción cuando el sistema lo solicite.

No se permite eliminar profesores que tengan cursos asignados.

Si la persona también posee el rol de aprendiz, dicho rol debe conservarse.

## 7. Gestión de aprendices

### 7.1. Operaciones disponibles

- Registrar aprendiz.
- Buscar aprendiz por documento.
- Listar aprendices.
- Consultar cursos inscritos.
- Actualizar aprendiz.
- Eliminar aprendiz.

### 7.2. Registrar aprendiz

Ejemplo ficticio:

| Campo | Valor |
|---|---|
| Nombre | María López |
| Documento | 1000000002 |
| Edad | 20 |
| Teléfono | 3001234567 |
| Correo | maria@example.com |
| Dirección | Calle 10 |

El documento identifica al aprendiz y permite realizar consultas posteriores.

### 7.3. Actualizar aprendiz

Localizar al aprendiz mediante su documento e ingresar los nuevos datos personales y de contacto.

El documento no puede modificarse mediante esta operación.

### 7.4. Eliminar aprendiz

El sistema verifica que el aprendiz no tenga inscripciones relacionadas antes de permitir su eliminación.

Si la persona también posee el rol de profesor, dicho rol debe conservarse.

## 8. Gestión de cursos

### 8.1. Operaciones disponibles

- Registrar curso.
- Buscar curso.
- Listar cursos.
- Asignar profesor.
- Consultar aprendices inscritos.
- Actualizar curso.
- Eliminar curso.

### 8.2. Registrar curso

Ejemplo:

| Campo | Valor |
|---|---|
| Código | CUR-001 |
| Nombre | Programación en Python |
| Descripción | Fundamentos de programación |
| Duración | 48 horas |
| Modalidad | complementaria |

Las modalidades disponibles son:

- titulada
- complementaria

### 8.3. Asignar profesor

Seleccionar la opción 4 del menú de cursos.

Ingresar:

- Código del curso: CUR-001.
- Documento del profesor: 1000000001.

Ambos registros deben existir previamente.

### 8.4. Actualizar curso

Permite modificar el nombre, descripción, duración y modalidad del curso.

El código del curso permanece como identificador.

La asignación del profesor se administra mediante su operación correspondiente.

### 8.5. Eliminar curso

No se permite eliminar un curso que tenga inscripciones relacionadas.

## 9. Gestión de inscripciones

Las inscripciones relacionan aprendices con cursos.

### 9.1. Operaciones disponibles

- Registrar inscripción.
- Buscar inscripción.
- Listar inscripciones.
- Consultar inscripciones por aprendiz.
- Consultar inscripciones por curso.
- Cancelar inscripción.
- Finalizar inscripción.
- Actualizar inscripción.
- Eliminar inscripción.

### 9.2. Registrar inscripción

Ejemplo:

| Campo | Valor |
|---|---|
| Código | INS-001 |
| Documento del aprendiz | 1000000002 |
| Código del curso | CUR-001 |

El aprendiz y el curso deben existir previamente.

No se permite registrar dos inscripciones para la misma combinación de aprendiz y curso mientras exista el registro correspondiente.

### 9.3. Estados disponibles

| Estado | Descripción |
|---|---|
| Activa | Inscripción en desarrollo |
| Cancelada | Inscripción cancelada |
| Finalizada | Inscripción concluida |

```mermaid
flowchart TD
    A[Registro de inscripción] --> B[Activa]
    B --> C[Cancelada]
    B --> D[Finalizada]
```

### 9.4. Actualizar inscripción

Permite modificar la fecha de una inscripción activa.

Los identificadores y las relaciones originales con el aprendiz y el curso se conservan.

### 9.5. Eliminar inscripción

La inscripción debe cumplir las condiciones de eliminación establecidas por el sistema.

No se permite eliminar una inscripción que tenga calificaciones relacionadas ni una inscripción que se encuentre en un estado no permitido.

## 10. Gestión de calificaciones

### 10.1. Operaciones disponibles

- Registrar calificación.
- Consultar calificaciones.
- Buscar calificaciones relacionadas.
- Modificar calificación.
- Consultar promedio.
- Eliminar calificación.

### 10.2. Registrar calificaciones

La inscripción debe existir y encontrarse activa.

Ejemplo:

| Código | Inscripción | Nota |
|---|---|---:|
| NOT-001 | INS-001 | 3.0 |
| NOT-002 | INS-001 | 4.0 |
| NOT-003 | INS-001 | 5.0 |

Las notas deben encontrarse entre 0.0 y 5.0.

### 10.3. Calcular promedio

El sistema requiere un mínimo de tres calificaciones para determinar el promedio académico.

Ejemplo:

```text
Promedio = (3.0 + 4.0 + 5.0) / 3
Promedio = 4.00
Resultado = Aprobado
```

### 10.4. Interpretación del rendimiento

| Condición | Resultado |
|---|---|
| Menos de tres notas | Pendiente |
| Promedio inferior a 3.0 | Reprobado |
| Promedio igual o superior a 3.0 | Aprobado |

### 10.5. Modificar calificación

Ingresar el código de la calificación y proporcionar la nueva nota.

El sistema verifica que la inscripción permita modificaciones.

El promedio se calcula nuevamente considerando las notas actualizadas.

### 10.6. Eliminar calificación

Seleccionar la operación correspondiente e ingresar el código de la calificación.

No se permite eliminar calificaciones de inscripciones canceladas o finalizadas.

Si después de eliminar una nota quedan menos de tres calificaciones, el rendimiento vuelve a encontrarse pendiente.

## 11. Reportes académicos

El módulo de reportes permite consultar información consolidada.

### 11.1. Resumen académico

Presenta las cantidades registradas de:

- Profesores.
- Aprendices.
- Cursos.
- Inscripciones.
- Calificaciones.

### 11.2. Rendimiento por aprendiz

Permite consultar las notas, promedios y resultados académicos de un aprendiz.

### 11.3. Rendimiento por curso

Permite consultar los resultados académicos relacionados con un curso.

### 11.4. Reporte general de calificaciones

Presenta información consolidada de las calificaciones registradas, incluyendo estadísticas generales cuando existen datos disponibles.

## 12. Flujo completo de utilización

```mermaid
flowchart TD
    A[Registrar profesor] --> B[Registrar aprendiz]
    B --> C[Registrar curso]
    C --> D[Asignar profesor]
    D --> E[Registrar inscripción]
    E --> F[Registrar calificaciones]
    F --> G[Consultar promedio]
    G --> H[Consultar reportes]
    H --> I[Finalizar inscripción]
```

Antes de finalizar la inscripción, se recomienda verificar que las calificaciones y los datos académicos sean correctos.

## 13. Matriz de funcionalidades CRUD

| Módulo | Crear | Consultar | Actualizar | Eliminar |
|---|---|---|---|---|
| Profesores | Sí | Sí | Sí | Sí |
| Aprendices | Sí | Sí | Sí | Sí |
| Cursos | Sí | Sí | Sí | Sí |
| Inscripciones | Sí | Sí | Sí | Sí |
| Calificaciones | Sí | Sí | Sí | Sí |

Las operaciones de actualización y eliminación están sujetas a las reglas de negocio y restricciones de integridad.

## 14. Orden recomendado de eliminación

Para eliminar los registros de un ejercicio académico que todavía permita modificaciones, se recomienda respetar el siguiente orden:

1. Calificaciones.
2. Inscripciones.
3. Cursos.
4. Aprendices.
5. Profesores.

Este orden considera las relaciones existentes entre las entidades.

No deben eliminarse registros reales únicamente para realizar una demostración.

## 15. Manejo de errores frecuentes

| Situación | Acción recomendada |
|---|---|
| Documento duplicado | Consultar el registro existente |
| Código duplicado | Utilizar un identificador disponible |
| Profesor inexistente | Registrar primero el profesor |
| Aprendiz inexistente | Registrar primero el aprendiz |
| Curso inexistente | Registrar primero el curso |
| Nota fuera de rango | Ingresar un valor entre 0.0 y 5.0 |
| Inscripción duplicada | Consultar las inscripciones existentes |
| Eliminación restringida | Revisar los registros relacionados |
| Promedio pendiente | Registrar las calificaciones necesarias |
| Opción inválida | Seleccionar una opción disponible |
| Error de conexión | Verificar el contenedor MySQL |

## 16. Persistencia de la información

Los registros se almacenan en MySQL.

Para comprobar la persistencia:

1. Registrar información de ejemplo.
2. Consultar el registro.
3. Salir de la aplicación.
4. Ejecutar nuevamente `python main.py`.
5. Consultar el mismo registro.

La información debe continuar disponible.

## 17. Salida del sistema

Seleccionar la opción 0 del menú principal.

Cerrar la aplicación no elimina los registros almacenados en MySQL.

## 18. Buenas prácticas

- Verificar los datos antes de registrarlos.
- Utilizar identificadores únicos.
- Consultar los registros antes de modificarlos.
- Confirmar cuidadosamente las eliminaciones.
- No compartir credenciales.
- No utilizar información personal real en demostraciones.
- Verificar las calificaciones antes de finalizar una inscripción.
- Conservar copias de seguridad de la información.

## 19. Limitaciones

La aplicación dispone de una interfaz de consola y una API REST.

No cuenta actualmente con una interfaz gráfica, autenticación de usuarios ni administración de permisos por roles dentro de la aplicación.

Su utilización está orientada a un entorno académico controlado.

## 20. Validación funcional

El 3 de diciembre de 2026 se ejecutaron 723 pruebas automatizadas con MySQL habilitado.

Las 723 pruebas finalizaron correctamente, sin fallos ni omisiones.

La suite incluye pruebas de operaciones de consola, reglas de negocio, CRUD, persistencia e integración con la API REST.

Consultar [resultados de pruebas](resultados-pruebas.md).

## 21. Referencias

- [Manual de instalación](manual-instalacion.md)
- [Manual técnico](manual-tecnico.md)
- [Manual API REST](manual-api-rest.md)
- [Reglas de negocio](../fase-01/reglas-negocio.md)
- [Resultados de pruebas](resultados-pruebas.md)
- [README principal](../../README.md)

## 22. Uso del cliente de consola Django

Inicia Django y abre la consola en otra terminal siguiendo los [comandos de arranque](../../README.md#inicio-de-django-y-de-la-consola-http). El cliente se comunica con Django mediante HTTP. Puedes consultar los mismos datos desde Swagger.

| Opción principal | Área de trabajo |
|---|---|
| `1` a `6` | Profesores, aprendices, cursos, modalidades, inscripciones y calificaciones, en ese orden. |
| `7` | Rendimiento por curso, aprendiz e inscripción, y promedio por inscripción. |
| `8` | Resumen, reporte de notas, promedio general, extremos y rendimiento. |
| `9` | Estado de la API. |
| `0` | Volver o salir, según el menú. |

Un recorrido de sustentación puede comenzar en `9` para consultar la salud de la API. Luego usa `4 → 2` para ver las modalidades, `3 → 2` para listar cursos y `8 → 1` para consultar el resumen académico. Para registrar una nota, `6 → 1` solicita el código, permite seleccionar una inscripción y pide la nota y una fecha opcional. Consulta de nuevo el registro mediante `6 → 3`.

Los formularios se completan campo por campo. Al editar, Enter conserva el valor mostrado. Escribe `:cancelar` para abandonar el formulario. La eliminación pide confirmación y la consola muestra el resultado en tablas o el detalle de error devuelto por la API. Los datos ingresados en operaciones exitosas permanecen en MySQL al salir del menú.

Consulta la [matriz de 48 operaciones y 59 opciones](../../django_api/README.md#matriz-de-las-48-operaciones-desde-la-consola) y la [solución de problemas del cliente](../../django_api/README.md#solución-de-problemas-del-cliente).
