"""Download and validate a real source snapshot for a restricted Databricks workspace."""
import argparse,json
from pathlib import Path
from agrodata import *
p=argparse.ArgumentParser();p.add_argument('--start',default='2012-1');p.add_argument('--end',default='2025-4');p.add_argument('--root',default='backup');a=p.parse_args();start=fmt(period(a.start));end=latest_end() if a.end=='auto' else fmt(period(a.end));out=Path(a.root)/f'{start}_{end}';out.mkdir(parents=True,exist_ok=True);data={};digests={}
for c in SERIES:
    b=fetch(url(c,start,end));data[c],_=parse(c,b,start,end);digests[c]=sha(b);(out/f'{c}.response').write_bytes(b)
checks=quality(data,start,end)
if not all(checks.values()):raise SystemExit(str(checks))
(out/'manifest.json').write_text(json.dumps({'start':start,'end':end,'sha256':digests,'checks':checks},indent=2),encoding='utf-8');print(out.resolve())
