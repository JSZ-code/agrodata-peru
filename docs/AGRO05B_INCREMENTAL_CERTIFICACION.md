# AGRO05B — certificación incremental e idempotencia
Fecha: 2026-12-06, America/Lima. Expediente recibido y auditado: AGRO05B_20261206_234413_289727_EVIDENCE.zip (49.504 bytes, 60 archivos y una entrada de directorio). SHA-256: 50ffd23a26f263aa09821e995c71e55d1ff0b236f669d29035a39cc873043f16. CRC correcto y 59/59 huellas del índice verificadas.

| Snapshot | Run | Hechos |
|---|---|---:|
| Base | 175032313745389 | 672 |
| Incremental | 751350566772298 | 708 |
| Reejecución | 215850691777202 | 708 |

Se reconstruyeron 36 valores desde los 12 JSON originales de 2026-T1 a T3, aplicando DECIMAL(24,8), ROUND_HALF_UP. Los dos lotes Silver coinciden con los 36 valores y hashes esperados; los 672 hechos históricos conservan valores y hashes. Los dos snapshots Gold contienen exactamente las mismas 708 claves, valores y hashes. Cada run tiene 6 tareas SUCCESS, 12 controles Gold PASS, cero cuarentena y 12/12 hashes Bronze coincidentes con la fuente local. Puntero final: 215850691777202. Schedule PAUSED. La idempotencia certificada se refiere al contenido publicado; se conservan snapshots separados por ejecución.

## Indicador actualizado
FOB agropecuario nominal enero–septiembre: 2025 USD 9.352,62886476 millones; 2026 USD 9.434,12224745 millones (+0,87%). No comparar 2026 parcial con 2025 completo.

## Pendientes
Certificar disparo por calendario (no run-now), actualización ordinaria, prueba de recuperación y dashboard. La programación habitual propuesta sigue siendo el día 25 a las 07:00 America/Lima; el bundle actual conserva PAUSED hasta verificar el disparo. La actualización ordinaria reconsulta el histórico completo para capturar revisiones; esto es distinto del backfill incremental certificado. No se ha recibido el ZIP específico AGRO05 de la primera prueba directa, pero la extracción API de AGRO05B está auditada.
