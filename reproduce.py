"""Rebuild quantitative results for Do You Need to Copy Buffett? No network access."""
from pathlib import Path
import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as windows
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('--msci', type=Path,help='Original ACWI ALL CAP Gross USD historyIndex XLS')
args=parser.parse_args()
src=args.msci or next(ROOT.glob('historyIndex*.xls'),None)
OUT=ROOT/('results' if src else 'results_without_msci')
OUT.mkdir(exist_ok=True)
def read(s,idx=None):
 return pd.read_csv(ROOT/'inputs'/f'{s}.csv',index_col=idx,float_precision='round_trip')
def save(x,n,index=False):
 pd.DataFrame(x).to_csv(OUT/(n+'.csv'),index=index,float_format='%.12g')
def close(x,y,tol=1.e-9):
 np.testing.assert_allclose(x,y,atol=tol,rtol=0,equal_nan=True)

required=['research_returns','sleeves','fmp_levels','qqq_volume']
missing=[k for k in required if not (ROOT/'inputs'/(k+'.csv')).exists()]
if missing:raise SystemExit('Missing local inputs '+', '.join(missing)+'. Read DATA.md or run python verify.py to check the included tables offline.')
H=read('research_returns','month')
assert list(H.index)==list(pd.period_range('1968-01','2025-12',freq='M').astype(str))
P=read('fmp_levels','month')
for c in P:
 assert P.loc[P[c].first_valid_index():,c].notna().all()
R=P.pct_change(fill_method=None)
AR=read('annual_returns','year')
Q=read('strategies','strategy')
K=list(Q.index[1:])
a=read('accounts','fy')
a.loc[1980:,'PA']=[P.at[f'{y}-12','BRKA'] for y in a.index[15:]]
a['PB']=[0 if y<1996 else P.at[f'{y}-12','BRKB']*1500/a.at[y,'ratio'] for y in a.index]
a['E']=(a.PA*a.A_out+a.PB*a.B_out)/1e6
z=a.F_signal+a.DP_min-a.pool_cash_hi
a['L1']=1+z/a.E
a['L2']=1+(a.F_signal+a.D-a.C0)/a.E
a['L3']=1+(a.F_signal+a.D)/a.E
a['L4']=1+(a.assets_L4-a.BE0-a.nci-a.S-a.cash_L4)/a.E
a['L5']=1+z/a.BE0
a['L1H']=1+(a.F_signal+a.DP_max-a.pool_cash_lo)/a.E
a['L4A']=a.L4+a.nci/a.E
for col in ['I','N']:a['L1'+col]=a.L1+a[col]/a.E
save(a,'leverage_ledger',True)
fy=read('fiscal_year_used','month')
raw=pd.DataFrame({j:fy[j].map(a[j.split('_')[1]]) for j in fy})
ev=read('disclosures','fy')
for j in fy:
 if j[:2]=='B_':
  signal=pd.Series(np.nan,index=fy.index)
  for y,t in ev[j].dropna().items():
   if t in signal.index:signal[t]=y
  close(signal.ffill(),fy[j])
assert (raw.min()>0).all() and fy.max().max()<=2024
L=raw.clip(upper=3);save(L,'exposure',True)
M=read('other_inputs','month');months=M.index
M=M.join(R).join(H[['MKT','RF']])
assert len(M)==438 and months[0]=='1989-07' and months[-1]=='2025-12'
# A user-supplied MSCI export is optional. No MSCI time series is redistributed.
if src is not None:
 sheet=pd.read_excel(src,sheet_name='History Index',header=None)
 assert sheet.iloc[2,1]=='Gross' and sheet.iloc[3,1]=='USD' and sheet.iloc[6,1].startswith('ACWI ALL CAP')
 dt=pd.to_datetime(sheet.iloc[7:,0],format='%b %d, %Y',errors='coerce').dt.strftime('%Y-%m')
 levels=pd.Series(pd.to_numeric(sheet.iloc[7:,1].astype(str).str.replace(',','',regex=False),errors='coerce').values,index=dt).dropna()
 levels=levels.loc['2007-12':'2025-12']
 assert list(levels.index)==list(pd.period_range('2007-12','2025-12',freq='M').astype(str))
 if not (levels > 0).all():raise ValueError('Index levels must be positive')
 M['ALLCAP']=levels.pct_change(fill_method=None)
 assert M.ALLCAP.count()==216
else:
 print('MSCI export absent. All other results will be recalculated. See DATA.md.')
checks=read('annual_checks','year').join(AR,how='outer')
for k,ret in {'BRKA':R.BRKA,'SPTR':R.SPTR,'QQQ':R.QQQ}.items():
 checks[k]=(1+ret).groupby(ret.index.str[:4].astype(int)).prod(min_count=12)-1
for k,source in [('BRKA','brka_AR'),('SPTR','SPTR_AR')]:
 checks[k+'_difference_pp']=100*(checks[k]-checks[source])
 assert checks[k+'_difference_pp'].abs().max()<.051,(k,checks[k+'_difference_pp'].abs().max())
assert checks.BRKA.count()==45
save(checks,'calendar_checks',True)
vol=read('qqq_volume','month');vol=vol.groupby(vol.index.str[:4]).sum();vol['shares_day']=vol.shares/vol.days;vol['dollars_day']=vol.close_times_volume/vol.days
save(vol,'liquidity',True)
base={k:d.set_index('month').join(H[k].rename('plain')) for k,d in read('trading_inputs').groupby('code',sort=False)}
mix={'SP90':('SPTR','RF'),'SPY90':('SPY','RF'),'VOOBIL':('VOO','BIL'),'SPYBIL':('SPY','BIL')}
def pairs(*keys):return {k:1/len(keys) for k in keys}
W={'HML_L':pairs('bm2','bm5'),'SMB_L':pairs('bm0','bm1','bm2'),'RMW_L':pairs('op2','op5'),'CMA_L':pairs('inv0','inv3'),'MOM':pairs('mom2','mom5'),'QUAL':pairs('qsmall','qbig'),'VR60':pairs('TV60','IV60'),'VR1':pairs('TV1a','IV1a'),'TV1_20':pairs('TV1a','TV1b'),'IV1_20':pairs('IV1a','IV1b'),'MKT':{'MKT':1}}
W['S5']=pairs(*[name+str(i) for name in ('bm','inv','op') for i in range(3)])
def join(*parts):
 w={}
 for p in parts:
  for u,b in W[p].items():w[u]=w.get(u,0.)+b/len(parts)
 return w
W['FF3']=join('MKT','SMB_L','HML_L')
W['CAR4']=join('MKT','SMB_L','HML_L','MOM')
W['FF5']=join('MKT','S5','HML_L','RMW_L','CMA_L')
X=read('sleeves','month')
for k in W:
 if k in base:close(X[list(W[k])].to_numpy()@list(W[k].values()),base[k].plain)
def finance(L,rf,bp):
 return np.maximum(0,L-1)*np.where(np.isnan(bp),0,rf+bp/120000)
def gain(x,L,rf,bp):return x*L+np.maximum(0,1-L)*rf-finance(L,rf,bp)
def position(k,i):
 d=M.iloc[i:];f=d.unit_fee.values;u=d.turnover.values
 if k in base:
  q=base[k].iloc[i:];x=q.plain.values
  f=q.halfspread.values+q.commission.values;u=q.turnover.values
  sleeves=[(wt,X[key].values[i:]) for key,wt in W[k].items()] if k in W else [(1,x)]
  return x,None,f,u,sleeves
 if k in mix:
  e,b=mix[k];return d[e].values,d[b].values,f,u,None
 return d[k].values,None,f,(u if k not in ('RF','BIL') else 0*u),([] if k=='RF' else [(1,d[k].values)])
def path(k,i,L,bp,unit=True):
 """Produce unbroken paths from any initial month i. Every subperiod starts without reset cost."""
 d=M.iloc[i:];rf=d.RF.values;x,y,fee,u,sleeves=position(k,i)
 def drift(z,r,ret):
  v=np.zeros_like(z)
  v[:,1:]=np.abs(z[:,1:]-z[:,:-1]*(1+r[:-1])/(1+ret[:,:-1]))
  return v
 if k in mix:
  w=np.full(len(d),.90)
  for t in range(1,len(d)):
   if d.index[t][-2:]!='01':
    old=w[t-1]*(1+x[t-1]);w[t]=old/(old+(1-w[t-1])*(1+y[t-1]))
  r=gain(w*x+(1-w)*y,L,rf,bp)
  step=drift(L*w,x,r)
  if mix[k][1]=='BIL':step+=drift(L*(1-w),y,r)
 else:
  w=0 if k in ('RF','BIL') else 1
  r=gain(x,L,rf,bp);step=np.zeros_like(r)
  for wt,z in sleeves:step+=wt*drift(L,z,r)
 reset=step*fee;tc=L*w*u*fee
 # 1x benchmark is the observed adjusted return. Factor portfolios pay trading costs also at 1x.
 if unit and k not in base:reset[0]=0;tc[0]=0
 return r-reset-tc,reset,tc+reset,L*w,finance(L,rf,bp)
# All displayed rates are percentages. Input returns are decimals.
def rate(x,freq=12):
 a=np.asarray(x)
 assert np.all(np.isfinite(a)) and (a>-1).all()
 return np.expm1(np.log1p(a).mean(axis=-1)*freq)*100
def dd(x):
 a=np.log1p(x).cumsum(axis=-1)
 return 100*np.expm1((a-np.maximum(0,np.maximum.accumulate(a,axis=-1))).min(axis=-1))
def ann(x):
 x=np.asarray(x)
 return np.prod(1+x.reshape(-1,12),axis=1)-1
def brk(y1,y2):return rate(AR.brka_AR.loc[y1:y2],1)
def eras():
 return [(1970,1989),(1990,2005),(2006,2025)]
def segment(y1,y2):return slice(f'{y1}-01',f'{y2}-12')
def historical(k,sig,bp):
 l=L[sig] if isinstance(sig,str) else sig
 return gain(H[k],l,H.RF,np.nan if bp is None else bp)
hist=[];annualwins=[];blocks=[]
for y1,y2 in eras()+[(1970,2025),(1990,2025)]:
 t=segment(y1,y2);b=brk(y1,y2)
 for k in ['CRSP_SP','MKT']+K:
  for tag,sig,bp in [('One',1,100),('Free','A_L1',None),('Bills','A_L1',0),('Base','A_L1',100),('High','A_L1',300),('Triple',3,None)]+([(m,m,100) for m in L if m[0]!='B' and m[-1] not in 'IN'] if k=='CRSP_SP' else []):
   ret=historical(k,sig,bp).loc[t].to_numpy()
   if (ret<=-1).any():
    assert tag=='Triple'
    continue
   g=rate(ret);d=dd(ann(ret))
   hist.append([y1,y2,k,tag,len(ret),g,b,g-b,d,np.mean(L.loc[t,sig]) if isinstance(sig,str) else sig])
   if tag=='Base' and k in K and (y1,y2) in eras():
    for y in range(y1,y2-8):
     if f'{y}-01'>=Q.at[k,'event']:
      b0=brk(y,y+9);g0=rate(ret[12*(y-y1):12*(y-y1+10)])
      annualwins.append([y1,y2,k,y,g0,b0,g0-b0])
save(pd.DataFrame(hist,columns='first last code model n cagr brk gap year_end_dd mean_L'.split()),'hindsight')
save(pd.DataFrame(annualwins,columns='first last code jan_start cagr brk gap'.split()),'available_decades')
# Common resampling indices within each era, independent across the two eras.
for width in [1,3,5]:
 rng=np.random.default_rng(20261230+width)
 def draw():
  i=rng.integers(20,size=(20000,(19+width)//width))
  return ((i[:,:,None]+np.arange(width))%20).reshape(20000,-1)[:,:20]
 ind=[draw(),draw()]
 for tag,lev in [('One',1.),('Fixed120',1.2),('L1','A_L1')]:
  b=[]
  for j,(y1,y2) in enumerate([eras()[0],eras()[2]]):
   x=ann(historical('CRSP_SP',lev,100).loc[segment(y1,y2)])
   y=AR.brka_AR.loc[y1:y2].to_numpy()
   b.append(rate(x[ind[j]],1)-rate(y[ind[j]],1))
  blocks.append([width,tag,*np.percentile(b[1]-b[0],[2.5,50,97.5])])
save(pd.DataFrame(blocks,columns=['years_per_block','model','p025','p50','p975']),'bootstrap')
# Publication comparisons ignore estimated trading costs on BOTH sides of the date.
decay=[]
for k in K:
 event=Q.at[k,'event']
 a0=H.loc[H.index<event];b0=H.loc[H.index>=event]
 if not len(a0):continue
 for window in [0,5,10]:
  w=12*window
  if w>min(len(a0),len(b0)):continue
  pre=a0.iloc[-w:] if w else a0;post=b0.iloc[:w] if w else b0
  a1=rate(pre[k]);b1=rate(post[k]);am=rate(pre.MKT);bm=rate(post.MKT)
  decay.append([k,event,window,pre.index[0],post.index[-1],len(pre),len(post),a1,am,a1-am,b1,bm,b1-bm,b1-a1,b1-bm-(a1-am)])
save(pd.DataFrame(decay,columns='code event years pre_start post_end pre_n post_n pre market_pre premium_pre post market_post premium_post delta_abs delta_premium'.split()),'publication')
# Scaled paths, including all five primary balance-sheet definitions and timing variants.
modes={'One':(1,100),'F110':(1.10,100),'F120':(1.20,100),'Base':('B_L1',100),'High':('B_L1',300),'Bills':('B_L1',0),'Free':('B_L1',np.nan)}
for bp in (25,50,150,200,400,500):
 modes['Spread'+str(bp)]=('B_L1',bp)
for bp in [0,200,300,500]:
 modes[f'F120_{bp}']=(1.20,bp)
for key in L:
 if L.loc[months,key].notna().all():modes[key]=(key,100)
tags=list(modes)
lev=np.array([np.full(len(months),v) if isinstance(v,float) or isinstance(v,int) else L.loc[months,v].to_numpy() for v,b in modes.values()])
bp=np.array([b for v,b in modes.values()])[:,None]
@lru_cache(200)
def paths(k,start):
 i=months.get_loc(start)
 return path(k,i,lev[:,i:],bp)
first={k:Q.at[k,'start'] for k in Q.index}
for k in ['SPTR','SPY','QQQ','VOO','BIL','ALLCAP']:
 if k in M:first[k]=M[k].first_valid_index()
for k,(u,v) in mix.items():first[k]=max(M[u].first_valid_index(),M[v].first_valid_index())
def test(k,start,end='2025-12',models=tags):
 assert start>=first[k] and end>=start
 sl=slice(start,end);br=M.BRKA.loc[sl].values;m=len(br)
 pos=months.get_loc(start);l=lev[:,pos:pos+m]
 rr,rs,tc,w,fi=[x[:,:m] for x in paths(k,start)]
 assert np.isfinite(rr).all(),(k,start)
 bg=rate(br);bd=dd(br)
 data=pd.DataFrame(dict(code=k,start=start,end=end,n=m,model=tags,brk=bg,brk_dd=bd,mean_L=l.mean(1),cagr=rate(rr),dd=dd(rr),gap=rate(rr)-bg,dd_gap=dd(rr)-bd,vol=rr.std(1,ddof=1)*np.sqrt(12)*100,cost_bp=tc.mean(1)*120000,finance_bp=fi.mean(1)*120000,zero_tc=rate(rr+tc),double_tc=rate(rr-tc),wealth_10000=1.e4*np.prod(1+rr,axis=1),brk_10000=1.e4*np.prod(1+br)))
 return data[data.model.isin(models)]
dates=sorted(set(Q.start))
scenarios=set()
for k,t in first.items():
 for u in [t,*dates,'1996-01','1999-04','2006-01','2006-03','2008-01','2014-03','2014-04','2014-05','2015-01','2016-01','2022-01']:
  if u>=t:scenarios.add((k,u,'2025-12'))
 for y1,y2 in [(1996,2005),(2006,2015),(2016,2025),(2022,2022),(1989,1995),(2008,2015)]:
  u=max('1989-07',str(y1)+'-01')
  if u>=t:scenarios.add((k,u,str(y2)+'-12'))
summary=pd.concat([test(*r) for r in sorted(scenarios)],ignore_index=True)
save(summary,'periods')
pp=[]
for k in K:
 x=summary[(summary.code==k)&(summary.start==first[k])&(summary.end=='2025-12')].set_index('model')
 z=summary[(summary.code=='SPTR')&(summary.start==first[k])&(summary.end=='2025-12')].set_index('model')
 pp.append([k,first[k],int(x.at['Base','n']),x.at['Base','brk'],*[x.at[j,'cagr'] for j in ['One','F110','F120','Base','High']],z.at['Base','cagr'],x.at['Base','dd'],x.at['Base','brk_dd']])
save(pd.DataFrame(pp,columns='code start n brk One F110 F120 Base High same_SPTR DD BRK_DD'.split()),'main_portfolios')
# For a fresh investment, offset the preceding month's reset on the first date.
# The 90/10 benchmark must also reset its initial equity weight to 90%.
wins=[];detail=[]
def roll(k,start,years,names,include_detail=True):
 n=12*years;pos=months.get_loc(start)
 if len(months)-pos<n:return
 ix=[tags.index(v) for v in names]
 r,rs,tc,_,_=paths(k,start)
 if k in mix:
  ret=np.stack([paths(k,t)[0][ix,:n] for t in months[pos:len(months)-n+1]],axis=1)
 else:
  ret=windows(r[ix],n,axis=1).copy()
  ret[:,:,0]+=rs[ix,:ret.shape[1]]
 b=windows(M.BRKA.values[pos:],n)
 bg=rate(b);bd=dd(b);cg=rate(ret);dr=dd(ret)
 for j,tag in enumerate(names):
  gap=cg[j]-bg;dg=dr[j]-bd
  wins.append([k,start,years,tag,len(bg),sum(gap>=0),sum(gap>=-.5),sum(gap>=-1),sum(gap>=-2),sum(abs(gap)<=1),sum((gap>=0)&(dg>=0)),sum((gap>=-1)&(dg>=0)),np.median(gap),np.median(dg)])
  if include_detail and years==10 and tag in ('Base','One','F120','High'):
   detail.append(pd.DataFrame(dict(code=k,first_allowed=start,model=tag,start=months[pos:pos+len(bg)],end=months[pos+n-1:],cagr=cg[j],brk=bg,dd=dr[j],brk_dd=bd,gap=gap,dd_gap=dg)))
for k in first:
 for lo in sorted(set([first[k],max(first[k],'2006-01'),max(first[k],'2006-03')])):
  for h in [5,10,15,20,30]:
   roll(k,lo,h,['One','F110','F120','Base','High','Free','Bills','Spread200','Spread500'] if k!='SPY' or h!=10 else tags)
for key in ['SPY','SPY90','SP90','SPTR']:
 roll(key,'2014-04',10,['One','Base','F120'])
df=pd.DataFrame(wins,columns='code start years model n match near05 near1 near2 within1 both pass_dd median_gap median_ddgap'.split())
save(df,'rolling_counts')
ddf=pd.concat(detail,ignore_index=True)
save(ddf[ddf.code!='ALLCAP'],'rolling_decades')
print('Completed',len(summary),'period/model rows and',len(df),'rolling summaries.')
# Realized-mean exposure controls use full-period information. Spread parity
# is a historical sensitivity, with financing assessed only above unit exposure.
def extra(k,start,end):
 i=months.get_loc(start);n=months.get_loc(end)-i+1
 ll=lev[tags.index('Base'),i:][None,:];avg=ll[:,:n].mean()
 rb=rate(M.BRKA.loc[start:end])
 def estimate(basis,target):
  return path(k,i,target,np.array([[basis]]),unit=False)[0][0,:n]
 t=estimate(100,np.full_like(ll,avg))
 lo,hi=0.,2500.
 if rate(estimate(lo,ll))<rb:cut='below bills'
 elif rate(estimate(hi,ll))>rb:cut='above 2500'
 else:
  for _ in range(42):
   mid=(lo+hi)/2
   if rate(estimate(mid,ll))>rb:lo=mid
   else:hi=mid
  cut=round((lo+hi)/2,3)
 return [k,start,end,avg,rate(t),dd(t),rate(estimate(100,ll)),rb,cut]
strips=[('1996-01','2005-12'),('2006-01','2015-12'),('2016-01','2025-12'),('2006-01','2025-12'),('2008-01','2025-12')]
extra_rows=[extra(k,t,u) for k in ['SPY','SPTR','MKT','ALLCAP'] if k in first for t,u in strips if t>=first[k]]
save(pd.DataFrame(extra_rows,columns='code start end mean_exposure fixed_at_mean fixed_dd variable brk parity_bp'.split()),'fixed_mean')
assert len(pp)==29 and len(K)==29 and len(dates)==12
print('All numerical consistency checks passed.')

# The 2013 shareholder letter was released on March 1, 2014.
# Use the next full calendar month, with a one-month sensitivity on either side.
trust=[]
for start,end in [('1996-01','2005-12'),('2006-01','2015-12'),('2016-01','2025-12'),('2006-01','2025-12'),('2014-03','2025-12'),('2014-04','2025-12'),('2014-05','2025-12')]:
 for k in ['SPY','SPY90','SP90']:
  for m in ('One','Base','F120'):
   r=summary.loc[(summary.start==start)&(summary.end==end)&(summary.code==k)&(summary.model==m)].iloc[0]
   trust.append(r[['start','end','n','code','model','brk','cagr','gap','brk_dd','dd','wealth_10000','brk_10000']])
save(pd.DataFrame(trust),'trust')
