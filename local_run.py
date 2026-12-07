"""Executable local reference; SQLite and CSV. Live and synthetic runs are isolated."""
import argparse,csv,json,sqlite3,uuid
from pathlib import Path
from contextlib import closing
from agrodata import *

def run(root,start,end,mode,backup=None):
    root=Path(root)/mode; root.mkdir(parents=True,exist_ok=True)
    raw=root/'bronze';raw.mkdir(exist_ok=True)
    run_id=uuid.uuid4().hex; audit=root/'control';audit.mkdir(exist_ok=True)
    data={}; rejected=[]; sources=[]
    try:
        synthetic=dict(fixture(start,end)) if mode=='synthetic' else {}
        for code in SERIES:
            body=synthetic[code] if mode=='synthetic' else (Path(backup)/f'{code}.response').read_bytes() if mode=='backup' else fetch(url(code,start,end))
            digest=sha(body); dest=raw/f'{code}_{digest}.json'
            if not dest.exists(): dest.write_bytes(body)
            sources.append({'code':code,'sha256':digest,'raw_file':dest.name,'url':url(code,start,end),'mode':mode})
            data[code],bad=parse(code,body,start,end);rejected.extend(bad)
        checks=quality(data,start,end)
        if not all(checks.values()): raise ValueError('Quality gate failed: '+str(checks))
        # Connection context commits/rolls back; closing() releases the OS handle.
        with closing(sqlite3.connect(root/'warehouse.sqlite')) as db, db:
            db.executescript('''CREATE TABLE IF NOT EXISTS silver(series_code TEXT,period_id INTEGER,fob_usd_m REAL NOT NULL,PRIMARY KEY(series_code,period_id));
            CREATE TABLE IF NOT EXISTS dim_series(series_code TEXT PRIMARY KEY,label TEXT,level TEXT);
            CREATE TABLE IF NOT EXISTS dim_period(period_id INTEGER PRIMARY KEY,year INTEGER,quarter INTEGER);
            CREATE TABLE IF NOT EXISTS fact_exports(series_code TEXT REFERENCES dim_series,period_id INTEGER REFERENCES dim_period,fob_usd_m REAL,PRIMARY KEY(series_code,period_id));''')
            # SQLite transaction: previous publication survives a failed model build.
            db.execute('PRAGMA foreign_keys=ON')
            for code,rows in data.items():
                db.executemany('INSERT INTO silver VALUES (?,?,?) ON CONFLICT(series_code,period_id) DO UPDATE SET fob_usd_m=excluded.fob_usd_m',[(code,p,float(v)) for p,v in rows.items()])
            db.executemany('INSERT OR IGNORE INTO dim_series VALUES (?,?,?)',[(c,n,'primary_detail' if c in DETAIL else 'sector_total' if c==TOTAL else 'sector_component') for c,n in SERIES.items()])
            db.execute('INSERT OR IGNORE INTO dim_period SELECT DISTINCT period_id,period_id/4,period_id%4+1 FROM silver')
            # Revalidate the complete candidate history, not only the supplied window.
            history={}
            for c,p,v in db.execute('SELECT series_code,period_id,fob_usd_m FROM silver'):
                history.setdefault(c,{})[p]=Decimal(str(v))
            periods=[p for rows in history.values() for p in rows]
            history_checks=quality(history,fmt(min(periods)),fmt(max(periods)))
            if not all(history_checks.values()):raise ValueError('Historical quality gate failed: '+str(history_checks))
            db.execute('DELETE FROM fact_exports');db.execute('INSERT INTO fact_exports SELECT * FROM silver')
            db.execute('''CREATE VIEW IF NOT EXISTS vw_exports AS SELECT f.*,s.label,s.level,p.year,p.quarter FROM fact_exports f JOIN dim_series s USING(series_code) JOIN dim_period p USING(period_id)''')
            db.execute('''CREATE VIEW IF NOT EXISTS vw_primary_ranking AS SELECT year,series_code,label,SUM(fob_usd_m) AS fob_usd_m,RANK() OVER(PARTITION BY year ORDER BY SUM(fob_usd_m) DESC) AS ranking FROM vw_exports WHERE level='primary_detail' GROUP BY year,series_code,label HAVING COUNT(*)=4''')
            db.execute('''CREATE VIEW IF NOT EXISTS vw_yoy AS SELECT a.*,CASE WHEN b.fob_usd_m>0 THEN (a.fob_usd_m/b.fob_usd_m-1)*100 END AS yoy_pct FROM vw_exports a LEFT JOIN fact_exports b ON a.series_code=b.series_code AND a.period_id=b.period_id+4''')
            db.execute('''CREATE VIEW IF NOT EXISTS vw_sector_mix AS SELECT a.year,a.quarter,a.period_id,a.label,a.fob_usd_m,100.0*a.fob_usd_m/NULLIF(b.fob_usd_m,0) AS share_pct FROM vw_exports a JOIN fact_exports b ON a.period_id=b.period_id AND b.series_code='PN43512BQ' WHERE a.level='sector_component' ''')
            db.execute('''CREATE VIEW IF NOT EXISTS vw_hhi AS WITH d AS (SELECT period_id,fob_usd_m,SUM(fob_usd_m) OVER(PARTITION BY period_id) AS denom FROM vw_exports WHERE level='primary_detail') SELECT period_id,10000.0*SUM((fob_usd_m/NULLIF(denom,0))*(fob_usd_m/NULLIF(denom,0))) AS hhi FROM d GROUP BY period_id HAVING COUNT(*)=9''')
            db.execute('''CREATE VIEW IF NOT EXISTS vw_seasonality AS WITH c AS (SELECT series_code,label,quarter,AVG(fob_usd_m) AS quarter_mean FROM vw_exports WHERE level='primary_detail' AND year IN (SELECT year FROM dim_period GROUP BY year HAVING COUNT(*)=4) GROUP BY series_code,label,quarter) SELECT *,quarter_mean/NULLIF(AVG(quarter_mean) OVER(PARTITION BY series_code),0) AS seasonality_index FROM c''')
            out=root/'bi'/run_id;out.mkdir(parents=True,exist_ok=True)
            for view in ('vw_exports','vw_primary_ranking','vw_yoy','vw_sector_mix','vw_hhi','vw_seasonality'):
                cur=db.execute('SELECT * FROM '+view)
                tmp=out/(view+'.tmp')
                with tmp.open('w',newline='',encoding='utf-8-sig') as f:
                    w=csv.writer(f);w.writerow([c[0] for c in cur.description]);w.writerows(cur)
                tmp.replace(out/(view+'.csv'))
            count=db.execute('SELECT COUNT(*) FROM fact_exports').fetchone()[0]
        latest=root/'bi'/'latest.tmp';latest.write_text(json.dumps({'run_id':run_id,'path':run_id}),encoding='utf-8');latest.replace(root/'bi'/'latest.json')
        report={'status':'PASS_LOCAL','mode':mode,'run_id':run_id,'start':start,'end':end,'checks':checks,'history_checks':history_checks,'fact_rows':count,'sources':sources,'quarantine':rejected}
    except Exception as e:
        report={'status':'FAIL','mode':mode,'run_id':run_id,'error':str(e),'sources':sources,'quarantine':rejected};raise
    finally:
        (audit/(run_id+'.json')).write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',default='output');p.add_argument('--start',default='2012-1');p.add_argument('--end',default='2025-4');p.add_argument('--mode',choices=['live','backup','synthetic'],default='live');p.add_argument('--backup');a=p.parse_args();print(json.dumps(run(a.root,a.start,latest_end() if a.end=='auto' else a.end,a.mode,a.backup),ensure_ascii=False,indent=2))
