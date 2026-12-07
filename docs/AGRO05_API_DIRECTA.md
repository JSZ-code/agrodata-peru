# AGRO05 — prueba de extracción directa BCRP

Evidencia: salida de consola comunicada por el autor, 2026-12-06 (America/Lima). El expediente AGRO05_20261206_233623_242253_EVIDENCE.zip aún no fue recibido para auditoría independiente.

- Run Databricks: 175032313745389 (Job agrodata_peru_pipeline).
- Resultado: TERMINATED SUCCESS; 6/6 tareas SUCCESS.
- El auditor comprobó source_mode=api en las 12 entradas Bronze, 12/12 controles Gold, publicación del nuevo snapshot y las mismas 672 claves que la versión certificada anterior (run 121475240561690).
- Revisiones de valor: 0. La extracción directa desde serverless funcionó para 2012-T1 a 2025-T4; no se infiere disponibilidad permanente de la red.
- Estado: DIRECT_API_RUN_PASS_REVIEW_PENDING. Schedule PAUSED.
- Pendiente: recepción del expediente, ampliación incremental 2026-T1 a 2026-T3 condicionada a cobertura real de las 12 series, prueba de reejecución, recuperación, programación y evidencia de disparo automático. No se afirma que existan ya los 36 nuevos registros.

La prueba incremental debe comparar contra el snapshot publicado, verificar claves históricas, valores y hashes, y exigir 12 controles y 708 hechos si los tres nuevos trimestres están disponibles. La programación permanece pausada hasta revisar los resultados.

## Cierre de la ampliación
[AGRO05B auditado](AGRO05B_INCREMENTAL_CERTIFICACION.md): 36 nuevos datos de 2026-T1–T3, 708 hechos publicados y reejecución idéntica. El expediente específico AGRO05 sigue pendiente de recepción; AGRO05B aporta evidencia independiente de extracción directa.
