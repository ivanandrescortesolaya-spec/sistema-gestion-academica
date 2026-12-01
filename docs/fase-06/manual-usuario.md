# Manual de usuario

## 1. Objetivo y alcance

Guía de la consola interactiva real de `main.py`, conectada a MySQL mediante `crear_sistema_mysql()`. Los datos y códigos de esta guía son ficticios.

## 2. Requisitos o conceptos previos

Tener configurada y disponible la base principal con el proceso descrito en [instalación](manual-instalacion.md). La consola no ofrece una opción `--pruebas`.

## 3. Desarrollo paso a paso

Ejecutar `python main.py`. El menú principal permite elegir profesores (1), aprendices (2), cursos (3), inscripciones (4), calificaciones (5), reportes (6) o salir (0). Cada submenú acepta `0` para volver.

1. **Profesor:** en Gestión de profesores, opción 1; ingresar nombre, documento, edad, profesión, código profesional y especialidad. Puede buscarse por documento o código, listarse y consultarse junto con cursos y aprendices asociados. La opción 6 actualiza datos profesionales/personales y 7 elimina si no tiene cursos asignados.
2. **Aprendiz:** opción 1 del menú de aprendices; ingresar nombre, documento, edad, teléfono, correo y dirección. Las demás opciones permiten buscar, listar, actualizar datos o eliminar. No se elimina con inscripciones relacionadas.
3. **Curso:** opción 1 en cursos; ingresar código, nombre, descripción, duración en horas y modalidad (`titulada` o `complementaria`). Puede buscarse/listarse; opción 4 asigna profesor por documento. Actualizar conserva código; eliminar requiere ausencia de inscripciones.
4. **Inscripción:** antes deben existir aprendiz y curso. Ingresar código, documento de aprendiz y código de curso. Se puede buscar, listar, consultar por aprendiz/curso, cancelar, finalizar, cambiar fecha o eliminar. La fecha usa `AAAA-MM-DD`; la actualización/eliminación ordinaria solo aplica a inscripción activa y la eliminación requiere que no haya calificaciones.
5. **Calificación:** registrar con código, código de inscripción y nota de 0 a 5. Se puede buscar/listar, modificar nota, consultar notas por inscripción/aprendiz/curso, consultar promedio/estado y eliminar. El estado de inscripción restringe cambios.
6. **Reportes:** consultar resumen, reporte general, o rendimiento por aprendiz, curso e inscripción.

Ejemplo académico: registrar tres notas `3.0`, `4.0` y `5.0` para una inscripción activa. El promedio esperado es `4.00`, estado `Aprobado` (umbral 3.0 y mínimo tres notas), según `GestionAcademica` y los gestores.

## 4. Ejemplos y evidencias

Una secuencia ficticia usa profesor `1000000001`, aprendiz `1000000002`, curso `CUR-001`, inscripción `INS-001` y calificaciones `NOT-001` a `NOT-003`. Deben ingresarse por los formularios interactivos; esos valores son ejemplos, no evidencia de una ejecución.

## 5. Validación y limitaciones

La consola captura errores de validación y persistencia en sus operaciones. Documentos y códigos identificadores no se editan mediante las operaciones ordinarias; la asignación de profesor y transición de estado tienen acciones propias. Dependencias relacionales impiden eliminaciones que dejarían datos académicos huérfanos. La consola de producción no ofrece selector de base de pruebas.

## 6. Referencias internas

[Consola](../../main.py), [fachada de aplicación](../../gestion_academica.py), [reglas de negocio](../fase-01/reglas-negocio.md), [instalación](manual-instalacion.md).
