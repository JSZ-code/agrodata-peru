-- Ejecutar en Databricks después de publicar. El catálogo puede parametrizarse.
-- P1: ranking de productos primarios (incluye Resto, categoría no individual).
SELECT * FROM agrodata.bi.vw_primary_ranking WHERE year=2025 ORDER BY ranking,series_code;
-- P2: variación interanual por trimestre; nulo cuando base cero o ausente.
SELECT * FROM agrodata.bi.vw_yoy WHERE year=2025 AND level='primary_detail' ORDER BY yoy_pct DESC NULLS LAST;
-- P3: índice estacional medio (1 = promedio de los cuatro trimestres, años completos).
SELECT * FROM agrodata.bi.vw_seasonality ORDER BY series_code,quarter;
-- P4: HHI de las nueve categorías publicadas de primarios (incluye agregado Resto).
SELECT * FROM agrodata.bi.vw_hhi ORDER BY period_id;
-- P5: primarios frente a manufacturas.
SELECT * FROM agrodata.bi.vw_sector_mix ORDER BY period_id,label;
