# AGRO04 R2 — Certificación Delta Lake y resultados de negocio

Fecha de ejecución: 2026-12-06 (America/Lima). Run Databricks 121475240561690. Fuente: respaldo real de BCRPData (PN43512BQ–PN43523BQ), 2012-T1 a 2025-T4.

## Evidencia auditada
Expediente AGRO04_R2_20261206_233105_306552_EVIDENCE.zip: CRC correcto, 57/57 huellas del índice correctas. Se reconstruyeron 672 claves y valores desde los 12 JSON originales, se verificaron 12/12 hashes Bronze y 672/672 coincidencias exactas Silver, Gold y vista base BI al aplicar DECIMAL(24,8), ROUND_HALF_UP. 50 valores redondeados; máximo USD 0,005. Puntero de publicación estable antes/después, seis tareas SUCCESS, 12 controles Gold PASS, cero cuarentena, 1.674 filas en seis vistas. Cuadre máximo de las dos jerarquías trimestrales: USD 0,01 en el dato almacenado. No se publican logs privados ni credenciales.

## Respuestas de negocio
FOB agropecuario nominal, millones USD: 2012 4085,09; 2024 12244,12; 2025 14428,77 (+17,84% anual).

| Producto | FOB 2025 (millones USD) | Variación anual % | Trimestre de mayor índice histórico |
|---|---:|---:|---|
| Arándanos | 2434,50 | 10,62 | T4 |
| Uvas | 1975,16 | 15,01 | T4 |
| Café | 1796,45 | 63,22 | T4 |
| Paltas | 1362,02 | 9,24 | T2 |
| Cacao | 912,69 | 23,36 | T3 |
| Espárragos | 408,14 | 0,43 | T4 |
| Mangos | 338,67 | 8,53 | T1 |
| Mandarinas | 291,97 | 0,76 | T3 |

Resto de primarios: 1479,91 millones USD en 2025; categoría agregada, no producto individual. Participación primaria sobre total: 64,26% (2012), 76,85% (2024), 76,23% (2025). HHI anual recalculado directamente desde las nueve categorías mutuamente excluyentes: 2303,63 (2012), 1513,58 (2024), 1512,53 (2025). No mide concentración empresarial ni destinos; Resto es un agregado. El HHI trimestral de la vista presenta una diferencia máxima de 0,01510 puntos frente al recálculo Decimal de alta precisión; es una observación de precisión de la expresión SQL, no de los hechos. HHI anual publicado en este documento proviene del recálculo, no del promedio de HHI trimestral. Estacionalidad basada en promedios FOB nominales 2012–2025, no volumen físico.

## Pendientes
Certificar conectividad BCRP desde cómputo serverless con una ejecución en modo api, y después incremento histórico, programación recurrente y evidencia de una ejecución programada. Mantener schedule PAUSED hasta verificar ruta de actualización. Power BI y presentación aún pendientes. Los controles de vistas derivadas del auditor original verifican principalmente cardinalidades; no se afirma certificación numérica exhaustiva de cada medida.
