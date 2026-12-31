"""Create market inputs locally, using the reader's FMP access or cached JSON."""
import argparse
import json
import os
from pathlib import Path
import urllib.parse
import urllib.request
import pandas as pd

ROOT = Path(__file__).resolve().parent
SOURCES = [('BRK-A','BRKA','1980-03'),('BRK-B','BRKB','1996-05'),
           ('^SP500TR','SPTR','1988-01'),('SPY','SPY','1993-01'),
           ('QQQ','QQQ','1999-03'), ('VOO','VOO','2010-09'), ('BIL','BIL','2007-05')]

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None

def chunks(folder, sym, mode, start):
    symbol = sym.replace('^','IDX')
    for year in range(int(start[:4]),2026,10):
        lo = max(start+'-01',str(year)+'-01-01')
        hi = str(min(year+9,2025))+'-12-31'
        path = folder / f'{symbol}_{mode}_{lo}_{hi}.json'
        if path.is_file():
            continue
        key = os.environ.get('FMP_API_KEY')
        if not key:
            raise SystemExit('Set FMP_API_KEY locally or pass --cached to use existing JSON files.')
        query = urllib.parse.urlencode(dict(symbol=sym,**{'from':lo,'to':hi}))
        url = 'https://financialmodelingprep.com/stable/historical-price-eod/'+mode+'?'+query
        req = urllib.request.Request(url,headers={'apikey':key,'Accept':'application/json'})
        try:
            with urllib.request.build_opener(NoRedirect()).open(req,timeout=90) as r:
                body = r.read()
            doc = json.loads(body)
            if not isinstance(doc,list) or len(doc)<2 or key.encode() in body:
                raise ValueError()
        except Exception as e:
            raise SystemExit(f'Fetch failed for {sym} {lo} to {hi} ({type(e).__name__}). Check plan and coverage.') from None
        path.write_bytes(body)

def daily(folder,sym,mode,start,cached):
    if not cached:
        chunks(folder,sym,mode,start)
    pattern = sym.replace('^','IDX')+'_'+mode+'_*.json'
    files = sorted(folder.glob(pattern))
    if not files:
        raise FileNotFoundError(pattern)
    d = pd.concat([pd.DataFrame(json.loads(p.read_bytes())) for p in files])
    d = d.loc[d.date.between(start+'-01','2025-12-31')].sort_values('date')
    col = 'adjClose' if mode=='dividend-adjusted' else 'close'
    if d.groupby('date')[col].nunique().max()!=1:
        raise ValueError('Conflicting dates in '+pattern)
    return d.drop_duplicates('date')

def build(folder,out,cached):
    folder.mkdir(parents=True,exist_ok=True)
    out.mkdir(parents=True,exist_ok=True)
    prices,dates = {},{}
    for sym,name,first in SOURCES:
        mode = 'full' if name in ['BRKA','BRKB','SPTR'] else 'dividend-adjusted'
        d = daily(folder,sym,mode,first,cached)
        last = d.groupby(d.date.str[:7]).last()
        expected = list(pd.period_range(first,'2025-12',freq='M').astype(str))
        if list(last.index)!=expected:
            raise ValueError(f'Incomplete {sym} price history. Check coverage through December 2025.')
        prices[name] = last['close' if mode=='full' else 'adjClose']
        dates[name] = last.date
    pd.DataFrame(prices).sort_index().to_csv(out/'fmp_levels.csv',index_label='month')
    pd.DataFrame(dates).sort_index().to_csv(out/'fmp_dates.csv',index_label='month')
    d = daily(folder,'QQQ','full','1999-03',cached)
    d['usd'] = d.close*d.volume
    d.groupby(d.date.str[:7]).agg(days=('date','size'),shares=('volume','sum'),
       close_times_volume=('usd','sum')).to_csv(out/'qqq_volume.csv',index_label='month')
    print('Prepared monthly levels and trading dates for seven securities and indices.')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--raw',type=Path,default=ROOT/'raw')
    ap.add_argument('--out',type=Path,default=ROOT/'inputs')
    ap.add_argument('--cached',action='store_true',help='Only read existing JSON files, offline')
    a=ap.parse_args()
    build(a.raw,a.out,a.cached)
