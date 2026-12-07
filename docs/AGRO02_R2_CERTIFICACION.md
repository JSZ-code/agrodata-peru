# AGRO02 R2 — acta de verificación (2026-12-06, America/Lima)

## Evidencia de la ejecución local comunicada por el autor
- Git 2.55.0.windows.3; Python 3.13.15; Windows PowerShell 5.1.
- 14/14 unittest OK; regresión de cierre de SQLite incluida.
- Pipeline sintético y pipeline real: PASS_LOCAL, 672 filas cada uno, 12 series × 56 trimestres (2012-Q1 a 2025-Q4).
- Lote real: 9/9 controles; 9/9 sobre histórico; cuarentena vacía.
- Run real: 64e7fba8eb0644c2a2bb26439deb7db5.
- Commit publicado: e1759242a79612903d3b0383672f1b1c9880b56d.
- Estado final del ejecutor: PUBLICATION_AND_LIVE_PASS.
- Evidencia original: AGRO02_R2_20261206_225956_881_EVIDENCE.zip (archivo recibido y auditado).

## Verificación independiente mediante GitHub
CI run [47746148510](https://github.com/JSZ-code/agrodata-peru/actions/runs/47746148510), conclusión success: Ubuntu/Python 3.12, Ubuntu/Python 3.13, Windows/Python 3.12 y Windows/Python 3.13, todos success.

## Límites de certificación
La certificación corresponde al motor local y al contrato aplicado a datos reales. La auditoría posterior del ZIP verificó CRC, los hashes de las 12 respuestas reales y 12 sintéticas, PRAGMA integrity_check de las dos bases y sus conteos. Ver [bitácora](BITACORA_EVIDENCIAS.md) y [manifiesto](evidence/manifest.json). No certifica Delta Lake, el Workflow de Databricks, una ejecución programada ni el dashboard Power BI. Los hitos posteriores se documentan en el acta AGRO04 R2; programación aún pendiente.
