"""Collect public FRED CSV data and official Fed speech RSS. No credentials needed."""
import csv, io, json, math, re, html, urllib.request, urllib.parse
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CACHE=ROOT/'data'/'last.json'
OUT=ROOT/'site'/'data.json'
SERIES={
 'DFEDTARL':'raw','DFEDTARU':'raw','PCEPI':'yoy','PCEPILFE':'yoy','CPIAUCSL':'yoy','CPILFESL':'yoy',
 'A191RL1Q225SBEA':'raw','UNRATE':'raw','PAYEMS':'diff','PCEC96':'yoy','INDPRO':'yoy',
 'DGS2':'raw','DGS5':'raw','DGS10':'raw','DGS30':'raw','T10Y2Y':'raw','FEDTARMD':'raw',
 'WALCL':'million','RRPONTSYD':'billion','WTREGEN':'million'
}
def read(url):
    req=urllib.request.Request(url,headers={'User-Agent':'MacroDashboard/1.0 (public data reader)'})
    with urllib.request.urlopen(req,timeout=35) as r:
        return r.read().decode('utf-8-sig')
def period(d,months):
    y,m=map(int,d[:7].split('-'))
    n=y*12+m-1-months
    return f'{n//12:04d}-{n%12+1:02d}'
def fetch_series(k,kind):
    now=datetime.now(timezone.utc)
    start=f'{now.year-4}-01-01'
    raw=read('https://fred.stlouisfed.org/graph/fredgraph.csv?'+urllib.parse.urlencode({'id':k,'cosd':start}))
    reader=csv.DictReader(io.StringIO(raw))
    rows=[]
    for row in reader:
        date=row.get('observation_date') or row.get('DATE') or row.get('date')
        try: v=float(row[k])
        except (ValueError,TypeError,KeyError): continue
        if date and math.isfinite(v): rows.append((date,v))
    rows.sort()
    if not rows: raise ValueError('no observations')
    monthly={d[:7]:v for d,v in rows}
    points=[]
    for d,v in rows:
        if kind=='yoy':
            prev=monthly.get(period(d,12))
            if not prev: continue
            v=(v/prev-1)*100
        elif kind=='diff':
            prev=monthly.get(period(d,1))
            if prev is None: continue
            v-=prev
        elif kind=='million': v/=1_000_000
        elif kind=='billion': v/=1000
        points.append({'d':d,'v':round(v,4)})
    if not points: raise ValueError('no transformed observations')
    return {'points':points[-420:]}
def clean(t): return ' '.join(html.unescape(re.sub(r'<[^>]+>',' ',t or '')).split())
def speeches():
    root=ET.fromstring(read('https://www.federalreserve.gov/feeds/speeches.xml'))
    result=[]
    for item in root.findall('.//item')[:15]:
        url=(item.findtext('link') or '').strip()
        if not url.startswith('https://www.federalreserve.gov/'): continue
        result.append({'title':clean(item.findtext('title')),'date':clean(item.findtext('pubDate')),'description':clean(item.findtext('description'))[:550],'url':url})
    if not result: raise ValueError('empty feed')
    return result
def main():
    old=json.loads(CACHE.read_text()) if CACHE.exists() else {}
    data={'series':old.get('series',{}),'speeches':old.get('speeches',[])}
    errors={}
    def worker(pair):
        k,kind=pair
        try: return k,fetch_series(k,kind),None
        except Exception as e: return k,None,type(e).__name__+': '+str(e)[:130]
    with ThreadPoolExecutor(max_workers=4) as ex:
        for k,value,err in ex.map(worker,SERIES.items()):
            if err: errors[k]=err
            else: data['series'][k]=value
    try: data['speeches']=speeches()
    except Exception as e: errors['speeches']=type(e).__name__+': '+str(e)[:130]
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({**data,'errors':errors,'checked_at':datetime.now(timezone.utc).isoformat()},ensure_ascii=False),encoding='utf-8')
    print(f"Collected {len(SERIES)-sum(k in errors for k in SERIES)} of {len(SERIES)} FRED series; errors: {errors}")
    if not data['series']: print('WARNING: all sources unavailable; UI will show unavailable, not invented figures.')
if __name__=='__main__': main()
