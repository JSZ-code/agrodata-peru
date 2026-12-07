# AGRODATA PERÚ
Proyecto final de Ingeniería de Datos. Autor: Jose Sayra. Versión 0.1.1: pipeline local y ejecución Databricks con respaldo real certificados; extracción directa, ampliación incremental e idempotencia certificadas; disparo periódico certificado y programación mensual activa.

## Problema
Convertir series públicas del BCRP sobre exportaciones agropecuarias en indicadores reproducibles para planificación comercial. Cinco preguntas: liderazgo por categoría primaria, crecimiento interanual, estacionalidad trimestral, concentración HHI y composición primarios/manufacturas. No se utilizan datos internos de empresas.

## Fuente y alcance
[BCRPData, series trimestrales](https://estadisticas.bcrp.gob.pe/estadisticas/series/trimestrales): PN43512BQ–PN43523BQ, FOB millones USD nominales, Perú, 2012–2025 (672 observaciones iniciales), ampliado y certificado hasta 2026-T3 (708 observaciones). Ver `agrodata.py` para catálogo. La API devuelve una serie por solicitud; el contrato de metadata y etiquetas de periodo pasó la validación local con la API real en AGRO02 R2. Se conserva el JSON original, no se atribuye a BCRP ningún resultado sintético.

```mermaid
flowchart LR
 A[BCRP API] --> B[Bronze: bytes + SHA256]
 B --> C[Silver: tipado, fechas, cuarentena]
 C --> D[Gold: hechos y dimensiones]
 D --> Q{Calidad 12 controles}
 Q -->|PASS| P[Puntero de publicación]
 P --> E[BI: seis vistas]
 E --> F[Power BI]
```

## Ejecución local reproducible
Python 3.12; biblioteca estándar (sin paquetes pip). En la raíz:

```sh
python -m unittest discover -s tests -v
python local_run.py --mode synthetic
python local_run.py --mode live --start 2012-1 --end 2025-4
```
La primera ejecución de datos usa una fixture explícita, no datos reales. `output/synthetic` y `output/live` son independientes. SQLite permite validar el flujo y exportar CSV sin Spark; Databricks es la implementación objetivo; se certificaron los hechos con el mismo lote y contrato decimal, no una equivalencia universal de motores. Los archivos y reportes se excluyen de Git.

## Despliegue Databricks
Requiere un workspace Free Edition, Unity Catalog y permisos para crear catálogo/esquemas/volumen/tablas (o indicar catálogo existente con permisos). Instalar/configurar Databricks CLI según documentación oficial. Desde la raíz:

```sh
databricks auth login --host https://<workspace>
databricks bundle validate
databricks bundle deploy
databricks bundle run agrodata_pipeline --params start=2012-1,end=2025-4,source_mode=api
```
`pipeline.py` es notebook fuente; `databricks.yml` define 6 tareas serverless dependientes, max_concurrent_runs=1, reintentos, timeout, parámetros y programación mensual activa (día 25, 07:00 America/Lima). `end=auto` usa el último trimestre completo con margen de 60 días; el margen es una política conservadora, no calendario oficial. Revisar disponibilidad y frescura real. El primer backfill 2012–2025 fue certificado en modo backup. La ruta directa, el incremento, la repetición y el disparo periódico de prueba fueron certificados; el calendario mensual está UNPAUSED. Si Free Edition rechaza CREATE CATALOG por ausencia de storage root, crear agrodata desde Catalog Explorer con Use default storage y continuar el despliegue. Si no hay red en serverless, ejecutar `python fetch_backup.py` desde un equipo con Internet, subir la carpeta resultante a `/Volumes/agrodata/bronze/backup/2012-1_2025-4/` tras crear el volumen y ejecutar con `source_mode=backup`. El backup verifica rango y SHA256 y nunca se confunde con modo API. Un backup estático no sustituye la automatización de datos nuevos; hace falta habilitar ruta de red o automatizar el staging externo antes de afirmar operación desatendida.

## Capas y grano
| Capa | Tabla | Grano |
|---|---|---|
| Bronze | payloads | Serie y hash de bytes originales |
| Bronze | run_inputs | Ejecución y serie |
| Silver | observations | Ejecución, serie, trimestre |
| Silver | quarantine | Registro nulo rechazado, con causa |
| Gold | dim_series | Código de serie y nivel jerárquico |
| Gold | fact_exports | Snapshot, serie, trimestre |
| Control | quality | Ejecución y prueba |
| Control | published | Puntero único de consumo |
| BI | vw_exports, vw_primary_ranking, vw_yoy, vw_sector_mix, vw_hhi, vw_seasonality | detalle y agregados compatibles |

En local, `dim_period` es tabla; en Databricks, `gold.dim_period` es vista por snapshot derivada de la clave trimestral. `period_id=4*año+trimestre-1`. En local se actualizan claves por UPSERT; en Databricks se preserva el histórico publicado, se sustituye el rango aportado y se valida la versión candidata antes de cambiar el puntero. La capa BI no suma totales y componentes a la vez. HHI usa las nueve categorías de primarios y denominador igual a su suma, no pretende medir concentración de empresas o mercados. Resto está agregado y sesga el HHI respecto al detalle de productos individuales. CAGR y análisis de destinos quedan fuera de v0.1. Tolerancias de cuadre de 1.5 y 5 millones USD son provisionales (máximo redondeo suponiendo valores enteros), se ajustan con precisión real documentada. Sin imputar nulos a cero.

## Pruebas, orquestación y recuperación
Pruebas unitarias y E2E SQLite: errores de esquema, fechas, nulos, duplicados, cuadre, idempotencia, backfill y vistas. Las 12 puertas Gold (serie, cobertura, volumen, nulos, rango, dos conciliaciones, denominadores, unicidad, relaciones, cobertura solicitada) impiden actualizar publicación ante error. Raw y snapshots se preservan; el puntero permite recuperar una publicación previa por operación controlada (script rollback y pruebas de concurrencia pendientes). No hay credenciales en el código. El Workflow inicial y sus 12 controles fueron certificados; quedan pendientes la prueba de recuperación ante fallo del pipeline y la primera ejecución mensual ordinaria.

## BI y demo
`sql/preguntas.sql` contiene las cinco consultas. Para Power BI Desktop, conectar a las vistas BI mediante el conector Databricks o importar los CSV de `output/live/bi/<run_id>` (identificado en `latest.json`); no usar `output/synthetic` como resultado real. `docs/bi.md` contiene diseño. PBIX/PBIP y demo real pendientes. La rúbrica y criterios están en `docs/rubrica.md`.

## Corrección v0.1.1

Se corrige el cierre explícito de conexiones SQLite en el pipeline y las pruebas, conservando COMMIT/ROLLBACK. Se agrega una prueba de cierre tanto en éxito como en rollback. CI incluye Windows y Linux con Python 3.12 y 3.13. La ejecución local real BCRP y la ejecución inicial Databricks en modo backup pasaron el 6 de diciembre de 2026.


## Evidencia AGRO02 R2
[Acta de certificación local y CI](docs/AGRO02_R2_CERTIFICACION.md): 14/14 pruebas Windows, 672 observaciones reales, 9/9 controles de lote, cero cuarentena; matriz CI 4/4 verde verificada en GitHub. Los archivos de evidencia fueron auditados; certificación Spark/Delta disponible en el acta AGRO04 R2.


## Certificación y trazabilidad
- [Bitácora de ingeniería](docs/BITACORA_EVIDENCIAS.md): fallos, correcciones, resultados y próximos pasos.
- [Manifiesto SHA-256](docs/evidence/manifest.json): nueve ZIP auditados y huellas de las 12 series originales, idénticas entre cuatro expedientes.
- [Certificación Delta Lake y cinco respuestas de negocio](docs/AGRO04_R2_CERTIFICACION.md): 6/6 tareas, 12/12 controles, 672/672 coincidencias en Silver/Gold/BI base, 1.674 filas BI; máximo redondeo USD 0,005. AGRO05 API directa exitosa según registro de consola; schedule estaba pausado en esa prueba. PBIX y demo pendientes.

- [AGRO05 — extracción directa](docs/AGRO05_API_DIRECTA.md): 6/6 tareas, 12/12 controles, 672 observaciones, cero revisiones de valor. Expediente completo pendiente de auditoría; ampliación y calendario certificados posteriormente.

- [AGRO05B — ampliación e idempotencia](docs/AGRO05B_INCREMENTAL_CERTIFICACION.md): 708 hechos publicados, 672 históricos intactos, 36 nuevos, 24/24 controles Gold en dos ejecuciones, cero cambios en repetición; disparo por calendario certificado posteriormente. La operación mensual será un refresco completo para recoger revisiones BCRP, no un delta estricto.

- [AGRO05C R2 — cierre de programación](docs/AGRO05C_PROGRAMACION.md): 25/25 hashes, 708/708 hechos reconciliados, 12/12 controles, calendario mensual UNPAUSED y bundle sincronizado. Primera ejecución ordinaria prevista el 25/12/2026; pendiente evidencia de esa ejecución.

## Dashboard interactivo

[Descargar y consultar el dashboard HTML](docs/dashboard/index.html): observatorio interactivo autónomo, datos certificados 2012-T1 a 2026-T3 (708 hechos), filtros de año y trimestre. Para ejecutarlo, descargar el archivo HTML y abrirlo en el navegador. El proyecto Power BI editable (PBIP) sigue pendiente de validación en Desktop; no se afirma que esté publicado en Power BI Service. GitHub Pages habilitado desde `main` / `/docs`; [build and deployment exitoso](https://github.com/JSZ-code/agrodata-peru/actions/runs/47755014118). **[Abrir observatorio web](https://jsz-code.github.io/agrodata-peru/)**. La respuesta HTTP y la interacción en navegador aún requieren verificación. El dashboard usa una copia fija certificada; la actualización de Databricks no modifica automáticamente el sitio.
