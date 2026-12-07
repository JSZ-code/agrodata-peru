"""AGRODATA: public BCRP data contracts. Python 3.12+, no external dependencies."""
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
import hashlib, json, re, time, unicodedata, urllib.request, urllib.error
BASE='https://estadisticas.bcrp.gob.pe/estadisticas/series/api'
LABELS=['Agropecuario','Productos primarios','Arándanos','Uvas','Café','Paltas','Cacao','Espárragos','Mangos','Mandarinas','Resto','Manufacturas de origen agrícola']
SERIES={f'PN{43512+i}BQ':name for i,name in enumerate(LABELS)}
TOTAL,PRIMARY='PN43512BQ','PN43513BQ'
DETAIL=tuple(f'PN{i}BQ' for i in range(43514,43523))
MANUFACTURING='PN43523BQ'
MISSING={'','n.d.','n.d','nd','n/a','null','-','s.d.','nan'}
def norm(s):
    return ' '.join(re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).split())
def period(s):
    s=str(s).strip().upper()
    for pattern,reverse in [(r'(?:T|Q)([1-4])[. /_-]?(\d{4}|\d{2})',True),(r'(\d{4})[. /_-]?(?:T|Q)?([1-4])',False),(r'([1-4])(?:T|Q)[. /_-]?(\d{4}|\d{2})',True)]:
        m=re.fullmatch(pattern,s)
        if m:
            y,q=map(int,m.groups()[::-1] if reverse else m.groups())
            if y<100: y+=2000
            if 2012<=y<=2099: return y*4+q-1
    raise ValueError(f'Periodo no reconocido: {s}')
def fmt(p): return f'{p//4}-{p%4+1}'
def latest_end(today=None):
    d=(today or date.today())-timedelta(days=60)
    return fmt(d.year*4+(d.month-1)//3-1)
def interval(start,end):
    a,b=period(start),period(end)
    if a>b: raise ValueError('Rango invertido')
    return range(a,b+1)
def url(code,start,end):
    if code not in SERIES: raise ValueError('Serie desconocida')
    return f'{BASE}/{code}/json/{fmt(period(start))}/{fmt(period(end))}/esp'
def sha(body): return hashlib.sha256(body).hexdigest()
def fetch(address,attempts=3):
    for i in range(attempts):
        try:
            req=urllib.request.Request(address,headers={'Accept':'application/json','User-Agent':'AGRODATA-Peru/0.1 academic'})
            with urllib.request.urlopen(req,timeout=25) as r:
                body=r.read(2_000_001)
            if len(body)>2_000_000: raise ValueError('Respuesta demasiado grande')
            return body
        except urllib.error.HTTPError as e:
            if e.code not in (429,500,502,503,504) or i+1==attempts: raise
            retry=e.headers.get('Retry-After','0')
            delay=max(2**(i+1),int(retry) if retry.isdigit() else 0)
            if delay>120: raise RuntimeError('Retry-After excede limite de espera') from e
        except (urllib.error.URLError,TimeoutError,ConnectionError):
            if i+1==attempts: raise
            delay=2**(i+1)
        time.sleep(delay)
def parse(code,body,start,end):
    obj=json.loads(body); meta=obj['config']['series']
    if len(meta)!=1: raise ValueError('Se esperaba una serie')
    name=norm(meta[0]['name']); wanted=norm(SERIES[code])
    # Exact suffix avoids identifying an aggregate as one of its children.
    if not name.endswith(wanted) or (wanted=='resto' and 'primarios' not in name): raise ValueError(f'Metadata no coincide: {code} {name}')
    rows={}; rejects=[]; expected=set(interval(start,end))
    for row in obj['periods']:
        k=period(row['name']); vals=row['values']
        if k in rows: raise ValueError('Periodo duplicado')
        if len(vals)!=1 or k not in expected: raise ValueError('Contrato de periodo/valor invalido')
        v=vals[0]
        if v is None or str(v).strip().lower() in MISSING:
            rows[k]=None; rejects.append((code,k,'missing',str(v))); continue
        try: d=Decimal(str(v))
        except InvalidOperation as e: raise ValueError('Valor no numerico') from e
        if not d.is_finite() or d<0: raise ValueError('Valor negativo o no finito')
        rows[k]=d
    if set(rows)!=expected: raise ValueError('Cobertura incompleta o inesperada')
    return rows,rejects

def quality(data,start,end):
    """Nine controls, no imputation. Tolerance is a documented provisional rounding policy."""
    keys=set(interval(start,end)); complete=set(data)==set(SERIES) and all(set(v)==keys for v in data.values())
    flat=[v for d in data.values() for v in d.values()]
    nonnull=all(v is not None for v in flat)
    valid=all(v is not None and v.is_finite() and v>=0 for v in flat)
    def reconcile(parent,children,tol):
        if not (complete and nonnull and valid): return False
        return all(abs(data[parent][p]-sum(data[c][p] for c in children))<=Decimal(tol) for p in keys)
    return {'series':set(data)==set(SERIES),'period_coverage':complete,'expected_count':len(flat)==len(SERIES)*len(keys),'not_null':nonnull,'nonnegative_finite':valid,'total_reconciliation':reconcile(TOTAL,[PRIMARY,MANUFACTURING],'1.5'),'primary_reconciliation':reconcile(PRIMARY,DETAIL,'5'),'positive_primary':complete and valid and all(data[PRIMARY][p]>0 for p in keys),'positive_total':complete and valid and all(data[TOTAL][p]>0 for p in keys)}
def fixture(start,end):
    """Explicit synthetic data; never accepted as live source."""
    for code,name in SERIES.items():
        values=[]
        for p in interval(start,end):
            leaves={c:Decimal(10+i+(p%4)) for i,c in enumerate(DETAIL)}
            primary=sum(leaves.values()); manufacturing=Decimal(30+p%4)
            d={**leaves,PRIMARY:primary,MANUFACTURING:manufacturing,TOTAL:primary+manufacturing}
            values.append({'name':f'T{p%4+1}-{p//4}','values':[str(d[code])]})
        full='Agropecuario - Productos primarios - '+name if code in DETAIL else name
        yield code,json.dumps({'config':{'series':[{'name':full}]},'periods':values}).encode()
