
# Resultados finales de pruebas

## 1. Introducción

Este documento consolida las evidencias de validación del Sistema de Gestión Académica durante su evolución y la integración final de la fase 06.

Se distingue entre pruebas históricas, ejecuciones parciales y validaciones integrales con MySQL.

## 2. Objetivos

- Verificar las reglas de negocio.
- Comprobar las operaciones CRUD.
- Validar la integración REST.
- Verificar la persistencia relacional.
- Comprobar el aislamiento de ambientes.
- Detectar regresiones.
- Documentar resultados reproducibles.

## 3. Estrategia de pruebas

El sistema utiliza unittest para ejecutar pruebas automatizadas.

Las pruebas se distribuyen entre componentes de dominio, aplicación, consola, API REST y persistencia MySQL.

## 4. Evolución histórica

| Etapa | Pruebas automatizadas |
|---|---:|
| Aplicación inicial | 182 |
| Validación de API y persistencia | 587 |
| CRUD completo | 723 |
| Validación final fase 06 | 723 |

La evolución representa un incremento de 541 pruebas respecto a la aplicación inicial.

## 5. Validación documental del 30 de noviembre de 2026

Durante la preparación inicial de la documentación final se ejecutó la suite sobre la revisión:

```text
883361163cce399fb0fbff9c04b1ae5f1c54da6f
```

Rama:

```text
feature/final-documentation
```

El entorno no disponía de la configuración necesaria para ejecutar la integración MySQL.

Después de instalar las dependencias requeridas, se obtuvo:

```text
Ran 723 tests in 2.230s

OK (skipped=152)
```

| Indicador | Resultado |
|---|---:|
| Pruebas contabilizadas | 723 |
| Pruebas aprobadas | 571 |
| Pruebas omitidas | 152 |
| Fallos | 0 |

Esta ejecución constituye una validación parcial y no una comprobación integral de persistencia.

## 6. Validación integral del 3 de diciembre de 2026

### 6.1. Identificación

| Campo | Valor |
|---|---|
| Fecha | 2026-12-03 |
| Hora local | 15:15:03 |
| Zona horaria | UTC-05:00 |
| Rama | docs/refine-final-documentation |
| Commit base | 330e596 |
| Integración | Pull request #26 |

### 6.2. Entorno

| Componente | Versión |
|---|---|
| Sistema operativo | Kubuntu |
| Python | 3.14.4 |
| Docker | 29.10.1 |
| Docker Compose | v5.7.1 |
| MySQL | 8.4 |
| Entorno virtual | .vend |

## 7. Verificación de dependencias

Comando:

```bash
python -m pip check
```

Resultado registrado:

```text
No broken requirements found.
```

No se reportaron dependencias incompatibles o rotas.

## 8. Verificación de infraestructura

Comando:

```bash
docker compose --env-file infra/.env \
    -f infra/docker-compose.yml up -d --wait
```

Resultado registrado:

```text
Container academic-mysql Starting
Container academic-mysql Started
Container academic-mysql Waiting
Container academic-mysql Healthy
```

| Indicador | Resultado |
|---|---|
| Contenedor | academic-mysql |
| Imagen | mysql:8.4 |
| Estado | healthy |
| Puerto publicado | 127.0.0.1:3307 |
| Puerto interno | 3306 |

## 9. Validación de sintaxis

```bash
python -m compileall -q api personas cursos \
    inscripciones calificaciones persistencia \
    tests main.py main_api.py gestion_academica.py
```

La ejecución no presentó errores de compilación en la salida registrada.

## 10. Ejecución integral

Comando utilizado:

```bash
RUN_MYSQL_TESTS=1 python -m unittest discover -s tests -t . -v
```

La variable RUN_MYSQL_TESTS habilita las pruebas de integración con MySQL.

## 11. Resultado final

Salida registrada:

```text
----------------------------------------------------------------------
Ran 723 tests in 26.409s

OK

real    0m26,544s
user    0m13,155s
sys     0m1,216s
```

Código de salida:

```text
0
```

## 12. Indicadores consolidados

| Indicador | Resultado |
|---|---:|
| Pruebas ejecutadas | 723 |
| Pruebas aprobadas | 723 |
| Pruebas fallidas | 0 |
| Errores de pruebas | 0 |
| Pruebas omitidas | 0 |
| Porcentaje de aprobación | 100 % |
| Tiempo de unittest | 26.409 segundos |
| Tiempo real | 26.544 segundos |
| Código de salida | 0 |

El porcentaje de aprobación corresponde a las pruebas ejecutadas y no debe interpretarse como porcentaje de cobertura del código.

## 13. Comparación de validaciones

| Indicador | 30 de noviembre | 3 de diciembre |
|---|---:|---:|
| Pruebas contabilizadas | 723 | 723 |
| Aprobadas | 571 | 723 |
| Omitidas | 152 | 0 |
| Fallidas | 0 | 0 |
| MySQL habilitado | No | Sí |
| Validación integral | No | Sí |

La ejecución final permitió comprobar las 152 pruebas que habían sido omitidas durante la preparación inicial de la documentación.

## 14. Escenarios evaluados

### 14.1. Dominio

- Validaciones de entidades.
- Herencia.
- Abstracción.
- Polimorfismo.
- Reglas académicas.

### 14.2. Profesores

- Registro y consulta.
- Actualización.
- Eliminación.
- Búsqueda por código.
- Restricciones de integridad.
- Conservación de roles compartidos.

### 14.3. Aprendices

- Registro y consulta.
- Actualización.
- Eliminación.
- Validación de contacto.
- Restricciones por inscripciones.

### 14.4. Cursos

- Registro y consulta.
- Actualización.
- Eliminación.
- Asignación de profesores.
- Restricciones por inscripciones.

### 14.5. Inscripciones

- Registro.
- Consulta.
- Actualización.
- Eliminación.
- Cancelación.
- Finalización.
- Prevención de duplicados.

### 14.6. Calificaciones

- Registro.
- Consulta.
- Modificación.
- Eliminación.
- Validación de rango.
- Cálculo de promedio.
- Restricciones por estado.

### 14.7. API REST

- Enrutamiento.
- Controladores.
- Validación de solicitudes.
- Serialización JSON.
- Respuestas HTTP.
- Cantidad de endpoints.
- Manejo de errores.

### 14.8. Persistencia

- Conexión MySQL.
- Aislamiento de bases.
- Repositorios.
- Transacciones.
- Rollback.
- Recuperación de información.

### 14.9. Concurrencia

- Registros duplicados concurrentes.
- Calificaciones concurrentes.
- Modificaciones concurrentes.
- Transiciones de estado.
- Continuidad del servidor.

## 15. Excepciones simuladas

Durante la ejecución se observaron registros de errores generados intencionalmente por pruebas HTTP.

Entre ellos:

- RuntimeError.
- ErrorOperacion.
- ErrorConexion.
- TypeError durante serialización.

Estas excepciones forman parte de los escenarios de validación del manejo de errores.

Las pruebas correspondientes finalizaron con estado `ok`, y la suite completa terminó con `OK`.

Por tanto, no representan fallos de la ejecución final.

## 16. Validación de endpoints

La API dispone de 43 endpoints.

| Método | Cantidad |
|---|---:|
| GET | 26 |
| POST | 5 |
| PUT | 5 |
| PATCH | 2 |
| DELETE | 5 |
| Total | 43 |

La suite incluye pruebas que verifican la cantidad de endpoints registrados.

## 17. Validación de Git

Durante la ejecución final se utilizaron:

```bash
git diff --check
git status
```

No se reportaron problemas de espacios en blanco.

Estado registrado:

```text
En la rama docs/refine-final-documentation
nada para hacer commit, el árbol de trabajo está limpio
```

Este estado corresponde al momento de la validación, antes de las mejoras documentales posteriores.

## 18. Reproducción de la evidencia

Desde la raíz del proyecto:

```bash
source .vend/bin/activate

docker compose --env-file infra/.env \
    -f infra/docker-compose.yml up -d --wait

python -m pip check

python -m compileall -q api personas cursos \
    inscripciones calificaciones persistencia \
    tests main.py main_api.py gestion_academica.py

RUN_MYSQL_TESTS=1 python -m unittest discover -s tests -t . -v
```

## 19. Conservación de resultados

La ejecución del 3 de diciembre fue registrada localmente mediante tee en:

```text
~/Desktop/validacion-final-fase-06.txt
```

Los archivos de evidencias deben revisarse antes de publicarse para evitar incluir credenciales o información privada.

## 20. Alcance y limitaciones

La validación demuestra que los 723 escenarios automatizados ejecutados finalizaron correctamente.

No se realizaron en esta sesión:

- Mediciones de cobertura.
- Pruebas formales de carga.
- Auditorías externas de seguridad.
- Instalaciones independientes desde cero en otros equipos.

Estas actividades pueden incorporarse como mejoras futuras.

## 21. Conclusiones

La validación integral del 3 de diciembre de 2026 complementó la ejecución parcial realizada durante la preparación de la documentación final.

Se aprobaron las 723 pruebas automatizadas, incluyendo la integración MySQL, sin fallos ni omisiones.

Los resultados respaldan el funcionamiento de las operaciones académicas, persistencia, API REST y escenarios CRUD evaluados.

## 22. Referencias

- [Estrategia de pruebas API](../fase-05/estrategia-pruebas-api.md)
- [Pruebas unitarias API](../fase-05/pruebas-unitarias-api.md)
- [Pruebas de integración API](../fase-05/pruebas-integracion-api.md)
- [Evidencias API](../fase-05/evidencias-pruebas-api.md)
- [Manual de instalación](manual-instalacion.md)
- [Conclusiones](conclusiones.md)
