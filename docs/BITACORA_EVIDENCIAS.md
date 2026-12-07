# Bitácora de ingeniería y evidencias — AGRODATA PERÚ

Actualización: 2026-12-07, America/Lima. El [manifiesto SHA-256](evidence/manifest.json) identifica los nueve expedientes auditados. Los ZIP permanecen bajo custodia del autor; se publican resultados depurados, no rutas privadas, identificadores de almacenamiento ni credenciales.

| Ejecución | Resultado | Hallazgo / decisión |
|---|---|---|
| AGRO02 22:55 | FAIL | 10/13 pruebas OK, 3 errores WinError 32 al eliminar SQLite temporal. No llegó a commit/push. |
| AGRO02 R2 23:00 | PASS | Cierre explícito de conexiones y regresión; 14/14 pruebas, publicación e ingestión real. |
| AGRO03 23:10 | FAIL | OAuth y respaldo correctos; creación de catálogo por API sin raíz de almacenamiento rechazada. |
| AGRO03 R2 23:19 | SUCCESS | Catálogo creado por UI con Default Storage; transferencia, bundle y Workflow exitosos. |
| AGRO04 23:24 | FAIL | Comparador original no aplicaba escala decimal de destino. |
| AGRO04 R2 23:31 | PASS | Comparación exacta bajo DECIMAL(24,8), HALF_UP. |
| AGRO05 | SUCCESS | Extracción directa desde serverless, 672 filas, 0 revisiones; expediente pendiente de auditoría. |
| AGRO05B | PASS auditado | Incremento de 36 hechos, 672 históricos intactos y reejecución idéntica (708 hechos). |
| AGRO05C | SUCCESS Workflow / FAIL auditor | Disparo PERIODIC; auditor Base64 CRLF rechazado, calendario restaurado PAUSED. |
| AGRO05C R2 | PASS auditado | 708 hechos conciliados, 25/25 hashes, calendario mensual UNPAUSED. |

## Auditoría independiente de expedientes

Los seis primeros archivos ZIP se abrieron y pasaron CRC; los cuatro nuevos contienen 132 entradas en total. Se calculó SHA-256 de cada ZIP y de las respuestas originales. El manifiesto del primer AGRO02 marca tests NOT_RUN pese a que el log contiene 13 pruebas ejecutadas y tres errores: es una limitación del registro de estado, no ausencia de pruebas.

AGRO02 R2: ambas bases SQLite (live y synthetic) pasaron PRAGMA integrity_check. Cada una contiene 672 registros Silver, 672 hechos, 12 series y 56 periodos. Los 24 JSON (12 reales, 12 sintéticos) coinciden con sus respectivos hashes de control. Cada modo exportó seis CSV con 1.674 filas de datos, excluyendo encabezados. Las dos poblaciones permanecen separadas.

AGRO03 y AGRO03 R2: los 12 archivos de respaldo coinciden con los 12 hashes de sus manifiestos respectivos. Los logs de R2 reportan validación de los bytes remotos, bundle validate OK, 16 archivos desplegados, un recurso Job creado y ejecución TERMINATED SUCCESS. El respaldo original contiene exactamente los mismos bytes que Bronze local real y el respaldo de AGRO04 R2: 12/12 series idénticas entre los cuatro expedientes. El índice conserva las huellas por serie.

## Hitos certificados
- [AGRO02 R2](AGRO02_R2_CERTIFICACION.md): commit e1759242a79612903d3b0383672f1b1c9880b56d; CI 4/4; 14 pruebas Windows; 9/9 controles locales.
- [AGRO04 R2](AGRO04_R2_CERTIFICACION.md): Databricks run 121475240561690; seis tareas, 12 controles Gold, 672/672 coincidencias Silver, Gold y BI base; 50 valores normalizados, máximo USD 0,005; cero cuarentena. Las seis vistas exportadas no implican certificación exhaustiva de todas las medidas derivadas.

## Siguiente acción
AGRO05 run 175032313745389 terminó SUCCESS según la consola del autor. Ver [acta AGRO05](AGRO05_API_DIRECTA.md). Incremento y reejecución certificados en [AGRO05B](AGRO05B_INCREMENTAL_CERTIFICACION.md). Disparo periódico y activación mensual certificados en [AGRO05C R2](AGRO05C_PROGRAMACION.md). Pendientes: HHI de alta precisión en SQL, prueba de recuperación ante fallo del pipeline, primera ejecución mensual ordinaria, Power BI, demo y presentación. La salida de consola confirma el éxito reportado, pero no certifica la disponibilidad de nuevos trimestres ni reemplaza la auditoría del expediente.
 
AGRO05B: séptimo ZIP auditado, CRC correcto, 59/59 huellas del índice verificadas. Ver acta y manifiesto actualizado.
