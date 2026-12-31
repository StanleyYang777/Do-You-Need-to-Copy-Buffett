"""Small independent cross-checks. Run after reproduce.py with the original MSCI export."""
import math
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parent
arg=argparse.ArgumentParser()
arg.add_argument('--msci',type=Path,required=True)
a=arg.parse_args()
def dat(n,idx=None,sub='inputs'):return pd.read_csv(root/sub/(n+'.csv'),index_col=idx,float_precision='round_trip')
def results(n,idx=None):return dat(n,idx,'results')
def same(x,y):assert abs(x-y)<2.e-8,(x,y)
def compound(factors,months):return (math.prod(factors)**(12/months)-1)*100
x=pd.read_excel(a.msci,sheet_name=0,header=None)
assert x.iloc[6,1].split()[:3]==['ACWI','ALL','CAP']
pr=[float(str(s).replace(',','')) for s in x.iloc[7:224,1]]
ix=pd.to_datetime(x.iloc[7:224,0],format='%b %d, %Y').dt.strftime('%Y-%m').tolist()
assert len(set(ix))==217
M=dat('fmp_levels','month')
A=dat('accounts','fy')
Y=dat('fiscal_year_used','month')
E=dat('other_inputs','month')
B=dat('research_returns','month')
summary=results('periods',['code','start','end','model'])
def price(k,month):return M.at[month,k]
def exposure(y):
 eq=A.loc[y]
 equity=eq.A_out*(eq.PA if y<1980 else price('BRKA',str(y)+'-12'))
 if y>1995:equity+=eq.B_out*price('BRKB',str(y)+'-12')*(1500/eq.ratio)
 return min(3.,1+(eq.F_signal+eq.DP_min-eq.pool_cash_hi)*1.e6/equity)
def independently(k,ser,dates,margin,model):
 weights=[];g=[];net=1.;peak=1.;loss=0.;target0=None
 for t in range(1,len(ser)):
  ym=dates[t];rf=B.at[ym,'RF']
  current=exposure(int(Y.at[ym,'B_L1'])) if model in ['Base','High'] else 1.2 if model=='F120' else 1.
  growth=ser[t]/ser[t-1]
  raw=current*growth+(1-current)*(1+rf+(margin/120000 if current>1 else 0))
  traded=0. if target0 is None else abs(target0-current)
  cost=0. if model=='One' else E.at[ym,'unit_fee']*(traded+E.at[ym,'turnover']*current)
  target0=current*growth/raw
  net*=raw-cost
  peak=max(peak,net);loss=min(loss,net/peak-1)
 row=summary.loc[k,dates[1],dates[-1],model]
 same(row.cagr,(net**(12/(len(ser)-1))-1)*100)
 same(row.dd,loss*100)
 same(row.brk,100*((price('BRKA',dates[-1])/price('BRKA',dates[0]))**(12/(len(dates)-1))-1))
for m,spread in [('One',0),('F120',100),('Base',100),('High',300)]:
 independently('ALLCAP',pr,ix,spread,m)
 for b,e in [('1995-12','2005-12'),('2005-12','2015-12'),('2015-12','2025-12'),('2005-12','2025-12'),('2007-12','2025-12')]:
  for k in ['SPY','SPTR','QQQ']:
   v=M.loc[b:e,k]
   if v.notna().all():independently(k,list(v),list(v.index),spread,m)
for k in ['HML_L','BM','CRSP_SP']:
 for bp,sc in [(None,'Free'),(0,'Bills'),(100,'Base')]:
  vals=[]
  for ym,row in B.loc['1970-01':'1989-12'].iterrows():
   w=exposure(int(ym[:4])-1)
   f=0 if bp is None else row.RF+bp/120000
   vals.append(1+w*row[k]+max(0,1-w)*row.RF-max(0,w-1)*f)
  same(compound(vals,240),results('hindsight',['code','first','last','model']).loc[k,1970,1989,sc].cagr)
q=results('main_portfolios');assert len(q)==29
for x,exp in [(q.iloc[:12],(0,2,4,4,3,0)),(q.iloc[12:],(5,11,13,11,11,17))]:
 assert tuple(int((x[col]>=x.brk).sum()) for col in ['One','F110','F120','Base','High','same_SPTR'])==exp
assert ((q.iloc[12:].Base>=q.iloc[12:].same_SPTR).sum())==5
d=results('publication')
for lag,n,na,nprem in [(0,28,13,23),(5,28,8,17),(10,20,9,8)]:
 s=d[d.years==lag]
 assert (len(s),sum(s['post']<s.pre),sum(s.premium_post<s.premium_pre))==(n,na,nprem)
c=results('rolling_counts',['code','start','years','model'])
for k,date,n,match,both in [('SPY','2006-01',121,111,30),('MOM66','2006-01',121,105,0),('BETA','2006-01',121,65,44),('ALLCAP','2008-01',97,16,1)]:
 s=c.loc[k,date,10,'Base'];assert (s.n,s.match,s.both)==(n,match,both)
print('Passed independent scalar checks for the MSCI workbook, FMP benchmarks, early value portfolios, cohort counts and rolling tests.')
# Independent buy-and-hold share counts within each calendar year.
trust=results('trust',['code','start','end','model'])
def trust_path(start,last,equity='SPY'):
 dates=M.loc[start:last].index
 opening=M.index[M.index.get_loc(start)-1]
 shares=cash=0.
 wealth=high=1.
 worst=0.
 for i,month in enumerate(dates):
  if i==0 or month.endswith('-01'):
   shares=.9*wealth/M.at[opening,equity]
   cash=.1*wealth
  cash*=1+B.at[month,'RF']
  wealth=shares*M.at[month,equity]+cash
  high=max(high,wealth);worst=min(worst,wealth/high-1)
  opening=month
 return (wealth**(12/len(dates))-1)*100,100*worst,wealth*1e4
for start in ('2014-03','2014-04','2014-05','2006-01','2016-01'):
 for name,series in [('SPY90','SPY'),('SP90','SPTR')]:
  t=trust.loc[name,start,'2025-12','One']
  ret,drop,value=trust_path(start,'2025-12',series)
  same(t.cagr,ret);same(t.dd,drop)
  assert abs(t.wealth_10000-value)<1.e-5
pairs=[]
for month in M.loc['2014-04':'2016-01'].index:
 start=M.index.get_loc(month)
 end=M.index[start+119]
 ret,drop,_=trust_path(month,end)
 levels=M.BRKA.iloc[start-1:start+120].to_numpy()
 brk=((levels[-1]/levels[0])**.1-1)*100
 loss=100*min(levels/np.maximum.accumulate(levels)-1)
 pairs.append((int(ret>=brk),int(ret>=brk and drop>=loss)))
assert len(pairs)==22 and tuple(np.sum(pairs,axis=0))==(3,3)
print('Independent 90/10 share ledger verified across entry dates and 22 windows.')
