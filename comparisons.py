"""Date-matched tests for the working paper. Only derived comparisons are exported."""
from pathlib import Path
import pandas as pd
import numpy as np
import argparse
def make(folder):
 out=Path(folder)
 def get(x):return pd.read_csv(out/(x+'.csv'))
 def save(x,t):x.to_csv(out/(t+'.csv'),index=False,float_format='%.12g')
 p=get('main_portfolios'); codes=p.code.tolist()
 a=get('rolling_decades')
 c=get('rolling_counts')
 def first(k):
  m=a[(a.code==k)&(a.model=='Base')]
  x=m[m.first_allowed==m.first_allowed.min()].sort_values('start')
  assert x.start.is_unique
  return x.set_index('start')
 bmk=first('SPTR')
 assert len(bmk)==319
 cols=['code','start','n','eligible_decades','match','near1','within1','both','pass_dd','sp_matches','sp_both','beat_sp','median_gap','median_ddgap']
 rows=[];details=[];check5=[]
 for i,q in p.iterrows():
  x=first(q.code)
  assert len(x)==max(0,q.n-119)
  t=c[(c.code==q.code)&(c.start==q.start)&(c.model=='Base')].set_index('years')
  assert t.loc[5,'n']==q.n-59
  check5.append(t.loc[5].to_dict())
  if not len(x):
   rows.append([q.code,q.start,q.n,0]+[np.nan]*(len(cols)-4))
   continue
  assert x.index[0]==q.start and x.index[-1]=='2016-01'
  y=bmk.loc[x.index]
  assert (x.end==y.end).all() and np.allclose(x.brk,y.brk)
  s=(x.gap>=0).astype(int)
  h=((x.gap>=0)&(x.dd_gap>=0)).astype(int)
  r=[int(x.shape[0]),s.sum(),(x.gap>=-1).sum(),(x.gap.abs()<=1).sum(),h.sum(),((x.gap>=-1)&(x.dd_gap>=0)).sum()]
  assert r==t.loc[10,['n','match','near1','within1','both','pass_dd']].tolist()
  rows.append([q.code,q.start,q.n,*r,(y.gap>=0).sum(),((y.gap>=0)&(y.dd_gap>=0)).sum(),(x.gap>y.gap).sum(),x.gap.median(),x.dd_gap.median()])
  dl=pd.DataFrame(dict(code=q.code,first=q.start,end=x.end,match=s,both=h,delta=x.gap,dd_delta=x.dd_gap,sp_delta=y.gap,vs_sp=x.gap-y.gap))
  details.append(dl.reset_index())
 detail=pd.concat(details,ignore_index=True)
 assert not detail.duplicated(['start','code']).any()
 save(pd.DataFrame(rows,columns=cols),'all_decades')
 save(pd.DataFrame(check5),'all_five_year')
 save(detail,'matched_decades')
 # Keep the original menu fixed at the first date on which the whole group could enter.
 lists=[5,8,9,10,11,12,17,18,19,23]
 data=[]
 for count in lists:
  start=p.start.iloc[count-1]
  g=detail[detail.code.isin(codes[:count]) & (detail.start>=start)].groupby('start')
  for date,m in g:
   assert len(m)==count and m.end.nunique()==1
   b=bmk.loc[date]
   data.append([count,date,b.end,m.match.sum(),m.both.sum(),(m.vs_sp>0).sum(),m.delta.median(),b.gap,b.dd_gap])
 save(pd.DataFrame(data,columns=['menu','start','end','match','both','beat_sp','median_gap','sp_gap','sp_ddgap']),'fixed_menus')
 # Preserve separation of actual publication anchor and entry. Include PE post only.
 rules=pd.read_csv(Path(__file__).parent/'inputs/strategies.csv').set_index('strategy')
 pp=get('publication'); hp=pd.read_csv(Path(__file__).parent/'inputs/research_returns.csv',index_col='month')
 def ann(r):return np.expm1(12*np.log1p(r).mean())*100
 rows=[]
 for k in codes:
  t=rules.at[k,'event']
  for years in [0,5,10]:
   pre=hp[hp.index<t];post=hp[hp.index>=t]
   if years and min(len(pre),len(post))<years*12:continue
   if years:pre=pre.iloc[-12*years:];post=post.iloc[:12*years]
   pair=[k,years,rules.at[k,'publication'],t,rules.at[k,'start']]
   for sl in [pre,post]:
    pair.extend([sl.index.min(),sl.index.max(),len(sl),ann(sl[k]),ann(sl.MKT),ann(sl[k])-ann(sl.MKT)])
   rows.append(pair)
 dates=pd.DataFrame(rows,columns=['code','years','issue','event','entry']+[x+'_'+j for x in ['pre','post'] for j in ['start','end','n','portfolio','market','premium']])
 u=dates.dropna(subset=['pre_premium']).merge(pp,on=['code','years'])
 assert len(u)==len(pp)
 for j in ['pre','post']:np.testing.assert_allclose(u[j+'_premium'],u['premium_'+j],atol=1e-7)
 save(dates,'dated_premiums')
 # Symmetric start-date perturbation around 1970. Annual controls, before trading costs.
 h=get('hindsight'); y=pd.read_csv(Path(__file__).parent/'inputs/annual_returns.csv',index_col='year')
 lx=get('exposure').set_index('month').A_L1
 e=[]
 for t in range(1968,1973):
  sl=hp.loc[str(t)+'-01':str(t+19)+'-12']
  l=lx.loc[sl.index]; b=np.expm1(np.log1p(y.brka_AR.loc[t:t+19]).mean())*100
  for mode in ['Free','Base']:
   v=sl[codes].mul(l,axis=0).add((1-l).clip(lower=0)*sl.RF-(l-1).clip(lower=0)*(sl.RF+.01/12)*(mode=='Base'),axis=0)
   rr=ann(v);best=rr.idxmax()
   if t==1970:
    ref=h.query("first==1970 and last==1989 and model==@mode").set_index('code').loc[codes]
    np.testing.assert_allclose(rr,ref.cagr,atol=1e-7)
   e.append([t,t+19,mode,b,best,rr.max(),(rr>=b).sum()])
 save(pd.DataFrame(e,columns=['first','last','model','brk','leader','leader_cagr','matches']),'early_dates')
 # Extract the raw annual curves and the effective dates separately.
 l=get('leverage_ledger');dis=pd.read_csv(Path(__file__).parent/'inputs/disclosures.csv')
 cols=['L'+str(i) for i in range(1,6)]
 save(l[['fy']+cols].merge(dis[['fy','date']+['B_'+i for i in cols]],on='fy',validate='1:1'),'annual_curves')
 print('Complete strategy-decade pairs',len(detail),'portfolios',detail.code.nunique(),'entry months',detail.start.nunique())
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('--folder',default=Path(__file__).parent/'results')
 make(ap.parse_args().folder)
