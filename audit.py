"""Recompute the paper's appendices from the archived inputs with an independent scalar wealth recursion."""
from pathlib import Path
import pandas as pd, numpy as np, math, sys
here=Path(__file__).resolve().parent
root=Path(sys.argv[1]) if len(sys.argv)>1 else here
def get(name,idx=None,src='inputs'):
 return pd.read_csv(root/src/(name+'.csv'),index_col=idx,float_precision='round_trip')

def same(x,y,tol=1e-7):
 np.testing.assert_allclose(x,y,atol=tol,rtol=0,equal_nan=True)
def cagr(X,n=12):
 return (math.prod(1+r for r in X)**(n/len(X))-1)*100
H=get('research_returns','month'); P=get('fmp_levels','month'); Q=get('strategies','strategy').drop('MKT'); keys=list(Q.index)
K=[f'L{i}' for i in range(1,6)]
A=get('accounts','fy'); E=get('disclosures','fy'); Y=get('fiscal_year_used','month')
assert A.index.tolist()==list(range(1965,2026))
R=get('leverage_ledger','fy','results'); L=get('exposure','month','results')
calc=[]
for year,a in A.iterrows():
 pa=a.PA if year<1980 else P.at[str(year)+'-12','BRKA']
 pb=0 if year<1996 else P.at[str(year)+'-12','BRKB']*(1500/a.ratio)
 cap=(pa*a.A_out+pb*a.B_out)/1e6
 net=a.F_signal+a.DP_min-a.pool_cash_hi
 vals=[1+net/cap,1+(a.F_signal+a.D-a.C0)/cap,1+(a.F_signal+a.D)/cap,1+(a.assets_L4-a.BE0-a.nci-a.S-a.cash_L4)/cap,1+net/a.BE0]
 calc.append([year,cap,*vals])
 same(vals,R.loc[year,K].astype(float))
 same(cap,R.at[year,'E'],1.e-5)
raw=pd.DataFrame(calc,columns=['fy','ME',*K]).set_index('fy')
assert raw[K].count().min()==61
same(get('annual_curves','fy','results')[K].values,raw[K].values)
time={}; rollb={}; used={}
for k in K:
 u={};eff={}
 for y,dis in E.iterrows():
  if pd.notna(dis['B_'+k]):
   assert (pd.Period(dis.date,'M')+1).strftime('%Y-%m')==dis['B_'+k]
   eff[dis['B_'+k]]=y
 fy=None
 for t in H.index:
  y=int(t[:4])
  if t in eff: fy=eff[t]
  for flag,num in [('A',y-1),('B',fy),('C',y-(1 if t[-2:]>='07' else 2)),('D',y-2)]:
   col=flag+'_'+k
   assert (pd.isna(Y.at[t,col]) and num==None) or Y.at[t,col]==num
   val=min(3,raw.at[num,k]) if num else np.nan
   assert (pd.isna(val) and pd.isna(L.at[t,col])) or abs(val-L.at[t,col])<1.e-8
   if flag=='B':u[t]=num
   time.setdefault(col,{})[t]=val
 used[k]=u
 print('Year inputs',k,len(raw), 'used B',len(set(u.values())-{None}), 'missing', [y for y in range(1988,2025) if y not in set(u.values())], 'capped FY',raw.index[raw[k]>3].tolist())
T=pd.DataFrame(time);U=pd.DataFrame(used)
assert T.index.tolist()==H.index.tolist()
pub=[]
for k,q in Q.iterrows():
  i=H.index.searchsorted(q.event)
  for n in [0,5,10]:
   cnt=12*n
   if min(i,len(H)-i)<cnt:continue
   before=H.iloc[i-cnt if n else 0:i]
   after=H.iloc[i:i+cnt if n else len(H)]
   p,m=(cagr(before[v]) for v in [k,'MKT']) if i else (np.nan,np.nan)
   x,b=(cagr(after[v]) for v in [k,'MKT'])
   pub.append([k,n,len(before),len(after),p,m,p-m,x,b,x-b])
PUB=pd.DataFrame(pub,columns='code years pre_n post_n pre market_pre premium_pre post market_post premium_post'.split()).set_index(['code','years'])
q0=get('publication',['code','years'],'results')
same(PUB.loc[q0.index].values,q0[PUB.columns].values)
dates=get('dated_premiums',['code','years'],'results')
for k,q in Q.iterrows():
 r=dates.loc[(k,0)]
 assert q.event==r.event and q.start==max('1989-07',r.event)
 assert r.post_start==max('1968-01',q.event) and r.post_end=='2025-12'
 if k=='PE':assert r.pre_n==0 and pd.isna(r.pre_start)
 else:assert r.pre_start=='1968-01' and r.pre_end==str(pd.Period(r.event,'M')-1)
for ix,row in dates.iterrows():
 same(PUB.loc[ix].values,[row.pre_n,row.post_n,row.pre_portfolio,row.pre_market,row.pre_premium,row.post_portfolio,row.post_market,row.post_premium])
print('PE only',PUB.loc[('PE',0)].to_dict())
for n in [0,5,10]:
 tmp=PUB.xs(n,level='years').dropna()
 print('Horizon',n,len(tmp),tmp.premium_pre.mean(),tmp.premium_post.mean(),sum(tmp.premium_pre>tmp.premium_post),sum(tmp.pre>tmp.post))
f=get('trading_inputs').set_index(['code','month']);X=get('sleeves','month'); fees=get('other_inputs','month')
w={'SMB_L':'bm0 bm1 bm2','HML_L':'bm2 bm5','RMW_L':'op2 op5','CMA_L':'inv0 inv3','MOM':'mom2 mom5','QUAL':'qsmall qbig','TV1_20':'TV1a TV1b','IV1_20':'IV1a IV1b','VR1':'TV1a IV1a','VR60':'TV60 IV60','S5':'bm0 bm1 bm2 op0 op1 op2 inv0 inv1 inv2','FF3':'MKT SMB_L HML_L','FF5':'MKT S5 HML_L RMW_L CMA_L','CAR4':'MKT SMB_L HML_L MOM'}
def parts(k,wt=1.):
 if k not in w:return [(k,wt)]
 s=w[k].split()
 return [v for u in s for v in parts(u,wt/len(s))]
def precompute(k,dates,leverage='B_L1',scale=1.0):
 lev=T.loc[dates,leverage].to_numpy()
 rfs=H.loc[dates,'RF'].to_numpy(); d=fees.loc[dates] if k=='SPY' else f.loc[k].loc[dates]
 rf0=d.unit_fee.to_numpy() if k=='SPY' else (d.halfspread+d.commission).to_numpy()
 t=d.turnover.to_numpy()
 if k=='SPY':
  ret=P.SPY.pct_change(fill_method=None).loc[dates].to_numpy()
  sub=[(1.,ret)]
 else:
  ret=H.loc[dates,k].to_numpy()
  sub=[(amt,X.loc[dates,code].to_numpy()) for code,amt in parts(k)] if k in w else [(1,ret)]
 same(ret,sum(a*sr for a,sr in sub))
 whole=[];first=[]
 for ix,(l,mr,fund,turn,fee) in enumerate(zip(lev,ret,rfs,t,rf0)):
  fee=fee*scale
  cash=1-l
  gross=1+l*mr+cash*(fund+(.01/12 if cash<0 else 0))
  reb=0 if ix==0 else sum(a*abs(l-lev[ix-1]*(1+sr[ix-1])/prev) for a,sr in sub)
  first.append(gross-fee*l*turn)
  whole.append(first[-1]-fee*reb)
  prev=gross
 return first,whole
def evaluate(a):
 peak=account=1.; dd=0
 for i in a:
  account*=i;peak=max(peak,account);dd=min(dd,account/peak-1)
 return (account**(12/len(a))-1)*100,dd*100
def brk(dates):
 p=P.BRKA.loc[dates];b=P.BRKA.iloc[P.index.get_loc(dates[0])-1]
 vals=[b]+list(p);return (vals[-1]/b)**(12/len(p))*100-100,100*min(vals/np.maximum.accumulate(vals)-1)
C=get('all_decades','code','results')
V=get('rolling_decades',None,'results')
mx=get('main_portfolios','code','results')
wins=[]
for j,(k,q) in enumerate(Q.iterrows()):
 start=q.start
 assert C.at[k,'start']==q.start
 allDates=fees.loc[q.start:].index
 first,then=precompute(k,allDates)
 g,d=evaluate([first[0]]+then[1:])
 same([g,d],mx.loc[k,['Base','DD']].astype(float))
 off=allDates.get_loc(start)
 records=[]
 for i in range(off,len(allDates)-119):
  dt=allDates[i:i+120]; g,d=evaluate([first[i]]+then[i+1:i+120]);b,bd=brk(dt)
  diff=g-b;dddiff=d-bd
  match=diff>=0;near=diff>=-1;within=abs(diff)<=1; both=match and dddiff>=0;allow=near and dddiff>=0
  records.append([k,start,dt[0],dt[-1],g,b,d,bd,diff,dddiff,int(match),int(near),int(within),int(both),int(allow)])
 n=len(records);assert n==int(C.at[k,'eligible_decades'])
 if n:
  v=V[(V.code==k)&(V.first_allowed==start)&(V.model=='Base')].sort_values('start')
  assert list(v.start)==[r[2] for r in records] and list(v.end)==[r[3] for r in records]
  same(v[['cagr','brk','dd','brk_dd','gap','dd_gap']].to_numpy(),np.array([r[4:10] for r in records]))
  assert np.array_equal(np.array([r[-5:] for r in records]).sum(0),C.loc[k,['match','near1','within1','both','pass_dd']].astype(int))
 else:assert C.loc[k].iloc[-5:].isna().all()
 wins.extend(records)
W=pd.DataFrame(wins,columns=['Code','range','start','end','CAGR','BRK','MDD','BRK_DD','gap','ddgap','Match','Pass','Within','Both','PassDD'])
print('Checked every unique row for',len(W),'portfolio/decade pairs and',W.Code.nunique(),'portfolios with at least ten years.')
assert len(W)==4164 and len(W.start.unique())==319
Yret=get('annual_returns','year')
def hindsight(y1,y2,key='L1',delta=.01):
 samp=H.loc[f'{y1}-01':f'{y2}-12']
 l=T.loc[samp.index,'A_'+key].values
 cash=np.array([max(1-h,0)*rf-max(h-1,0)*(rf+delta/12 if delta!=None else 0)for h,rf in zip(l,samp.RF)])
 g={u:cagr(l*samp[u].values+cash) for u in keys+['CRSP_SP']}
 b=cagr(Yret.loc[y1:y2,'brka_AR'],1)
 return b,g
hp=get('hindsight',['code','first','last','model'],'results')
sr=get('periods',['code','start','end','model'],'results')
for y in K:
 dates=fees.loc['2006-01':].index; one,g=precompute('SPY',dates,'B_'+y); x,d=evaluate(g); _,h=hindsight(1970,1989,y)
 same(h['CRSP_SP'],hp.loc[('CRSP_SP',1970,1989,'A_'+y),'cagr'])
 same([x,d,T.loc[dates,'B_'+y].mean()],sr.loc[('SPY','2006-01','2025-12','B_'+y),['cagr','dd','mean_L']].astype(float))
print('Leverage robustness checks passed.')
sensitivity=[]
for start,end in [(1968,1987),(1969,1988),(1970,1989),(1971,1990),(1972,1991),(1968,1989)]:
 b,g=hindsight(start,end);_,free=hindsight(start,end,delta=None)
 passes=[k for k in keys if g[k]>=b];frees=[k for k in keys if free[k]>=b];best=max(keys,key=g.get)
 sensitivity.append([start,end,b,best,g[best],len(passes),len(frees)])
print('Sensitivity',sensitivity)
print('Passed 305 annual observations, four timing rules, dated publication comparisons, factor account recursions and complete rolling decades.')
