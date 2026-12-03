# Resultados de pruebas y evidencias

## 1. Objetivo y alcance

Registrar las verificaciones realizadas durante la preparación de la documentación final, distinguiéndolas de los resultados históricos del README y las fases anteriores.

## 2. Requisitos o conceptos previos

Las pruebas que mutan datos requieren una base aislada `sistema_gestion_academica_test` y el usuario `academic_test_user`. No se ejecutan contra la base principal.

## 3. Desarrollo paso a paso

### Registro de esta ejecución

| Campo | Resultado |
|---|---|
| Fecha | 2026-11-30 (zona horaria America/Bogota) |
| Rama | `feature/final-documentation` |
| Commit inspeccionado durante las pruebas | `883361163cce399fb0fbff9c04b1ae5f1c54da6f` (`develop`, HEAD al ejecutar las verificaciones). Los commits de documentación se crearon después. |
| Python | 3.14.10 |
| pip | 26.2.2 |
| MySQL / Docker | No verificados en ejecución |
| Dependencias | Instaladas desde requirements.txt; `pip check`: sin dependencias rotas. |
| Compilación | `python -m compileall -q api personas cursos inscripciones calificaciones persistencia tests main.py main_api.py gestion_academica.py`: terminó con código 0 (0.413 s). |
| Suite unittest | `python -m unittest discover -s tests -t . -q`: `Ran 723 tests in 2.230s`, `OK (skipped=152)` (duración total medida del comando: 2.914 s). |
| Integración MySQL | Omitida: no existe `infra/.env`; no se inició servicio ni se configuraron credenciales de pruebas. |
| Docker Compose | No comprobado por falta del archivo privado requerido. |
| API con MySQL / CRUD persistente | Omitidos; dependen de MySQL. |
| Evidencia capturada | No se generaron capturas. La salida real de los comandos anteriores es la evidencia disponible en esta sesión. |

Comprobación de dependencias:

```text
python -m pip check
No broken requirements found.
```

La primera ejecución de unittest, antes de instalar `requirements.txt`, no pudo importar MySQL Connector y reportó errores de importación; luego se instalaron las dependencias declaradas y se repitió la suite con el resultado indicado arriba. Esa ejecución inicial no se contabiliza como aprobada.

## 4. Ejemplos y evidencias

Histórico documentado: README informa una regresión posterior al PR #24 con 723 aprobadas y cero fallos. Las guías de fases previas también contienen tiempos históricos diferentes (por ejemplo, 38.364 s). La cifra histórica de 723 aprobadas en 25.355 s citada para comparación en la solicitud no fue reproducida aquí. El resultado nuevo de esta sesión fue 723 casos ejecutados, 152 omitidos y estado `OK`; no equivale a 723 ejecutados sin omisiones.

## 5. Validación y limitaciones

No fue posible confirmar salud de Docker, conexión MySQL, persistencia CRUD ni los 152 tests omitidos porque falta configuración privada `infra/.env` e instancia de pruebas. No se intentó usar ni modificar la base principal. Las pruebas unitarias/API locales sí pasaron tras instalar dependencias. No se midió cobertura.

## 6. Referencias internas

[Estrategia de pruebas fase 05](../fase-05/estrategia-pruebas-api.md), [evidencias fase 05](../fase-05/evidencias-pruebas-api.md), [suite](../../tests/), [dependencias](../../requirements.txt), [plantilla](../../infra/.env.example).
