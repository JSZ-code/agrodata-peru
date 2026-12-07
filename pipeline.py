# Databricks notebook source
# MAGIC %md
# MAGIC # AGRODATA PERÚ — pipeline Medallion
# MAGIC Una tarea por etapa; publicación mediante puntero transaccional a una versión validada.
# COMMAND ----------
import re,json,os,sys
from pathlib import Path
from decimal import Decimal
from datetime import datetime,timezone
# Bundle/Git folder: agrodata.py is a sibling of this source notebook.
# On serverless, the project directory is normally on sys.path. If not, set the Git folder as CWD.
from agrodata import SERIES,TOTAL,PRIMARY,DETAIL,MANUFACTURING,period,fmt,interval,latest_end,url,fetch,sha,parse,quality
for key,default in [('catalog','agrodata'),('stage','setup'),('start','2012-1'),('end','auto'),('run_id',''),('source_mode','api')]:
    dbutils.widgets.text(key,default)
catalog=dbutils.widgets.get('catalog');stage=dbutils.widgets.get('stage');start=fmt(period(dbutils.widgets.get('start')));end=dbutils.widgets.get('end');end=latest_end() if end=='auto' else fmt(period(end));rid=dbutils.widgets.get('run_id');mode=dbutils.widgets.get('source_mode')
if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*',catalog) or not re.fullmatch(r'[A-Za-z0-9_\-]{1,100}',rid):raise ValueError('catalog/run_id invalidos; ejecutar el Job parametrizado')
if mode not in ('api','backup'):raise ValueError('Modo permitido: api o backup; nunca sintetico')
interval(start,end)
def t(name): return f'`{catalog}`.{name}'
def sql(s): return spark.sql(s)
def replace(table,rows,schema):
    spark.createDataFrame(rows,schema).write.format('delta').mode('overwrite').option('replaceWhere',f"run_id = '{rid}'").saveAsTable(f'{catalog}.{table}')
def setup():
    sql(f'CREATE CATALOG IF NOT EXISTS `{catalog}`')
    for layer in ['bronze','silver','gold','control','bi']:sql(f'CREATE SCHEMA IF NOT EXISTS {t(layer)}')
    sql(f'CREATE VOLUME IF NOT EXISTS {t("bronze.backup")}')
    defs={'bronze.payloads':'series_code STRING, digest STRING, raw_payload BINARY, source_url STRING, first_seen TIMESTAMP','bronze.run_inputs':'run_id STRING, series_code STRING, digest STRING, start_q STRING, end_q STRING, source_mode STRING','silver.observations':'run_id STRING, series_code STRING, period_id INT, fob_usd_m DECIMAL(24,8), digest STRING','silver.quarantine':'run_id STRING, series_code STRING, period_id INT, reason STRING, raw_value STRING','gold.fact_exports':'run_id STRING, series_code STRING, period_id INT, fob_usd_m DECIMAL(24,8), digest STRING','gold.dim_series':'series_code STRING, label STRING, level STRING','control.quality':'run_id STRING, check_name STRING, passed BOOLEAN','control.published':'slot STRING, run_id STRING, published_at TIMESTAMP'}
    for table,schema in defs.items():sql(f'CREATE TABLE IF NOT EXISTS {t(table)} ({schema}) USING DELTA')
    dim=[(c,n,'primary_detail' if c in DETAIL else 'sector_total' if c==TOTAL else 'sector_component') for c,n in SERIES.items()]
    spark.createDataFrame(dim,'series_code STRING,label STRING,level STRING').createOrReplaceTempView('incoming_dim')
    sql(f'MERGE INTO {t("gold.dim_series")} d USING incoming_dim s ON d.series_code=s.series_code WHEN NOT MATCHED THEN INSERT *')
    sql(f'''CREATE OR REPLACE VIEW {t('bi.vw_exports')} AS SELECT f.series_code,f.period_id,f.fob_usd_m,s.label,s.level,CAST(FLOOR(f.period_id/4) AS INT) AS year, pmod(f.period_id,4)+1 AS quarter FROM {t('gold.fact_exports')} f JOIN {t('control.published')} p ON f.run_id=p.run_id AND p.slot='active' JOIN {t('gold.dim_series')} s ON f.series_code=s.series_code''')
    sql(f'''CREATE OR REPLACE VIEW {t('gold.dim_period')} AS SELECT DISTINCT run_id,period_id,CAST(FLOOR(period_id/4) AS INT) AS year,pmod(period_id,4)+1 AS quarter FROM {t('gold.fact_exports')}''')
    v=t('bi.vw_exports')
    sql(f'''CREATE OR REPLACE VIEW {t('bi.vw_primary_ranking')} AS SELECT year,series_code,label,SUM(fob_usd_m) AS fob_usd_m,RANK() OVER(PARTITION BY year ORDER BY SUM(fob_usd_m) DESC) AS ranking FROM {v} WHERE level='primary_detail' GROUP BY year,series_code,label HAVING COUNT(*)=4''')
    sql(f'''CREATE OR REPLACE VIEW {t('bi.vw_yoy')} AS SELECT a.*,CASE WHEN b.fob_usd_m>0 THEN (a.fob_usd_m/b.fob_usd_m-1)*100 END AS yoy_pct FROM {v} a LEFT JOIN {v} b ON a.series_code=b.series_code AND a.period_id=b.period_id+4''')
    sql(f'''CREATE OR REPLACE VIEW {t('bi.vw_sector_mix')} AS SELECT a.year,a.quarter,a.period_id,a.label,a.fob_usd_m,100*a.fob_usd_m/NULLIF(b.fob_usd_m,0) AS share_pct FROM {v} a JOIN {v} b ON a.period_id=b.period_id AND b.series_code='{TOTAL}' WHERE a.level='sector_component' ''')
    sql(f'''CREATE OR REPLACE VIEW {t('bi.vw_hhi')} AS WITH d AS (SELECT period_id,fob_usd_m,SUM(fob_usd_m) OVER(PARTITION BY period_id) AS denom FROM {v} WHERE level='primary_detail') SELECT period_id,10000*SUM((fob_usd_m/NULLIF(denom,0))*(fob_usd_m/NULLIF(denom,0))) AS hhi FROM d GROUP BY period_id HAVING COUNT(*)=9''')
    sql(f'''CREATE OR REPLACE VIEW {t('bi.vw_seasonality')} AS WITH complete AS (SELECT year FROM {v} GROUP BY year HAVING COUNT(DISTINCT period_id)=4), c AS (SELECT series_code,label,quarter,AVG(fob_usd_m) AS quarter_mean FROM {v} WHERE level='primary_detail' AND year IN (SELECT year FROM complete) GROUP BY series_code,label,quarter) SELECT *,quarter_mean/NULLIF(AVG(quarter_mean) OVER(PARTITION BY series_code),0) AS seasonality_index FROM c''')

def ingest():
    records=[];inputs=[]; base=Path(f'/Volumes/{catalog}/bronze/backup')/f'{start}_{end}'
    for c in SERIES:
        u=url(c,start,end)
        if mode=='backup':
            manifest=json.loads((base/'manifest.json').read_text(encoding='utf-8'));body=(base/f'{c}.response').read_bytes()
            if manifest['start']!=start or manifest['end']!=end or manifest['sha256'][c]!=sha(body):raise ValueError('Respaldo no corresponde al contrato')
        else:body=fetch(u)
        digest=sha(body);records.append((c,digest,body,u,datetime.now(timezone.utc)));inputs.append((rid,c,digest,start,end,mode))
    spark.createDataFrame(records,'series_code STRING,digest STRING,raw_payload BINARY,source_url STRING,first_seen TIMESTAMP').createOrReplaceTempView('incoming_raw')
    sql(f'MERGE INTO {t("bronze.payloads")} d USING incoming_raw s ON d.series_code=s.series_code AND d.digest=s.digest WHEN NOT MATCHED THEN INSERT *')
    replace('bronze.run_inputs',inputs,'run_id STRING,series_code STRING,digest STRING,start_q STRING,end_q STRING,source_mode STRING')

def silver():
    raw=sql(f'''SELECT i.series_code,i.digest,i.start_q,i.end_q,p.raw_payload FROM {t('bronze.run_inputs')} i JOIN {t('bronze.payloads')} p ON i.series_code=p.series_code AND i.digest=p.digest WHERE i.run_id='{rid}' ''').collect()
    if len(raw)!=len(SERIES) or len({r.series_code for r in raw})!=len(SERIES):raise ValueError('Lote incompleto o duplicado')
    rows=[];reject=[];data={}
    for r in raw:
        if (r.start_q,r.end_q)!=(start,end):raise ValueError('Rango de entrada distinto')
        if sha(bytes(r.raw_payload))!=r.digest:raise ValueError('Hash crudo no coincide')
        data[r.series_code],bad=parse(r.series_code,bytes(r.raw_payload),start,end)
        rows.extend((rid,r.series_code,p,v,r.digest) for p,v in data[r.series_code].items());reject.extend((rid,*x) for x in bad)
    replace('silver.quarantine',reject,'run_id STRING,series_code STRING,period_id INT,reason STRING,raw_value STRING')
    checks=quality(data,start,end)
    if not all(checks.values()):raise ValueError(f'Calidad Silver: {checks}')
    replace('silver.observations',rows,'run_id STRING,series_code STRING,period_id INT,fob_usd_m DECIMAL(24,8),digest STRING')

def gold():
    # Snapshot nuevo: conserva historia aprobada, sustituye exclusivamente claves del backfill.
    s=t('silver.observations');g=t('gold.fact_exports');p=t('control.published')
    current=sql(f"SELECT series_code,period_id,fob_usd_m,digest FROM {s} WHERE run_id='{rid}'")
    if current.count()!=len(SERIES)*len(interval(start,end)):raise ValueError('Silver incompleto')
    old=sql(f"SELECT f.series_code,f.period_id,f.fob_usd_m,f.digest FROM {g} f JOIN {p} p ON p.slot='active' AND p.run_id=f.run_id WHERE f.run_id<>'{rid}'")
    from pyspark.sql import functions as F
    combined=current.unionByName(old.join(current.select('series_code','period_id'),['series_code','period_id'],'left_anti')).withColumn('run_id',F.lit(rid)).select('run_id','series_code','period_id','fob_usd_m','digest')
    # Materialize bounded source (12 series, quarterly) to avoid reading and overwriting same Delta table.
    rows=[tuple(r) for r in combined.collect()]
    replace('gold.fact_exports',rows,'run_id STRING,series_code STRING,period_id INT,fob_usd_m DECIMAL(24,8),digest STRING')

def validate():
    rows=sql(f"SELECT series_code,period_id,fob_usd_m FROM {t('gold.fact_exports')} WHERE run_id='{rid}'").collect()
    data={};duplicates=False
    for r in rows:
        d=data.setdefault(r.series_code,{})
        if r.period_id in d:duplicates=True
        d[r.period_id]=r.fob_usd_m
    if not rows:raise ValueError('Gold sin filas')
    checks=quality(data,fmt(min(r.period_id for r in rows)),fmt(max(r.period_id for r in rows)))
    checks['unique']=not duplicates
    checks['relationships']=sql(f"SELECT COUNT(*) FROM {t('gold.fact_exports')} f LEFT ANTI JOIN {t('gold.dim_series')} d ON f.series_code=d.series_code WHERE f.run_id='{rid}'").first()[0]==0
    checks['requested_window']=all(set(interval(start,end)).issubset(d) for d in data.values())
    replace('control.quality',[(rid,k,v) for k,v in checks.items()],'run_id STRING,check_name STRING,passed BOOLEAN')
    if not all(checks.values()):raise ValueError(f'Calidad Gold: {checks}')

def publish():
    r=sql(f"SELECT COUNT(*) n,SUM(CASE WHEN passed THEN 1 ELSE 0 END) ok FROM {t('control.quality')} WHERE run_id='{rid}'").first()
    if r.n!=12 or r.ok!=12:raise ValueError('No hay certificacion completa para publicar')
    sql(f"MERGE INTO {t('control.published')} d USING (SELECT 'active' slot,'{rid}' run_id,current_timestamp() published_at) s ON d.slot=s.slot WHEN MATCHED THEN UPDATE SET * WHEN NOT MATCHED THEN INSERT *")
    print('PUBLICADO',rid)

stages={'setup':setup,'bronze':ingest,'silver':silver,'gold':gold,'quality':validate,'publish':publish}
if stage not in stages:raise ValueError('Etapa desconocida')
print('START',rid,stage,start,end,mode)
if stage!='setup' and sql(f"SELECT COUNT(*) FROM {t('control.published')} WHERE slot='active' AND run_id='{rid}'").first()[0]:
    print('SKIP: run already published; new run required for changes')
else:
    stages[stage]()
print('PASS',rid,stage)
