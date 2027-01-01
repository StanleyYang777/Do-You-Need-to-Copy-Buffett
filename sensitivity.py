"""Rebuild the post-review diagnostics from monthly inputs. Run after reproduce.py.

The main paths and all headline table cells stay fixed. The calculations here
use independent compounding and drift accounting. No downloads or network calls.
"""
from pathlib import Path
import argparse
import pandas as pd
import numpy as np

root = Path(__file__).resolve().parent
cli = argparse.ArgumentParser()
cli.add_argument('--folder',choices=['results','results_without_msci'],default='results')
out = root/cli.parse_args().folder
def read(name,key='month',folder=root/'inputs'):
    return pd.read_csv(folder/(name+'.csv'),index_col=key,float_precision='round_trip')
def save(df,name):
    df.to_csv(out/(name+'.csv'),float_format='%.12g',index=False)
def performance(r):
    v=np.cumprod(np.r_[1.0,1.0+r])
    assert np.isfinite(v).all() and min(v)>0 and len(r)>0
    return 100*(v[-1]**(12/len(r))-1),100*min(v/np.maximum.accumulate(v)-1)
def check(a,b):
    np.testing.assert_allclose(a,b,rtol=0,atol=2e-8)
h=read('research_returns')
levels=read('fmp_levels')
px=levels.pct_change(fill_method=None)
parts=read('sleeves')
policies=read('strategies','strategy').drop('MKT')
annual=read('annual_returns','year')
ledger=read('leverage_ledger','fy',out)
terms=read('trading_inputs',None).set_index(['code','month'])
eligible=read('fiscal_year_used').loc['1989-07':'2025-12'].B_L1
L=eligible.map(ledger.L1).clip(upper=3)
check(L,read('exposure','month',out).loc[L.index,'B_L1'])
assert len(L)==438 and L.max()<3
age=L.index.str[:4].astype(int)-eligible
assert sum(age>2)==45
assert (eligible.loc['2025-03':]==2024).sum()==10
assert (ledger.loc[1969:1988,'L1'].loc[lambda x:x>2.5].index==[1974,1975]).all()
assert ledger.loc[2024,'pool_cash_hi']-ledger.loc[2024,'pool_cash_lo']==ledger.loc[2024,'S']==12769
check(ledger.loc[2024,'L1']+12769/ledger.loc[2024,'E'],ledger.loc[2024,'L1H'])

# 1. Prior year-end estimates in January, no execution charge, 1970-1989.
early=h.loc['1970-01':'1989-12']
y=annual.loc[1970:1989,'brka_AR']
benchmark=100*((1+y).prod()**(1/len(y))-1)
rows=[]
for key,cap in [('L1',2.),('L1',2.5)]+[(x,3.) for x in ['L1','L1H','L2','L3','L4','L5']]:
    l=ledger.loc[1969:1988,key].clip(upper=cap).to_numpy().repeat(12)
    rf=early.RF.to_numpy()
    for model,charge in [('Free',np.zeros(len(l))),('Bills',rf),('Base',rf+.01/12)]:
        pay=np.maximum(l-1,0)*charge
        cash=np.maximum(1-l,0)*rf
        r={k:performance(l*early[k].to_numpy()+cash-pay)[0] for k in policies.index}
        leader=max(r,key=r.get)
        wins=[k for k,g in r.items() if g>=benchmark]
        rows.append([key,cap,model,l.mean(),benchmark,len(r),len(wins),leader,r[leader],' '.join(wins)])
a=pd.DataFrame(rows,columns='measure cap rate mean_L brk rules matches best best_cagr matching_codes'.split())
assert (a.loc[a.rate!='Free','matches']==0).all()
assert a.loc[a.rate=='Free','matches'].tolist()==[0,0,2,2,2,4,7,0]
save(a,'early_sensitivity')

# 2. Each Table 2 portfolio starts a new account. Equal-weight components
# include overlapping holdings in multi-sort portfolios. No fee on opening.
components={
 'SMB_L':'bm0 bm1 bm2','HML_L':'bm2 bm5','RMW_L':'op2 op5','CMA_L':'inv0 inv3',
 'MOM':'mom2 mom5','QUAL':'qsmall qbig','TV1_20':'TV1a TV1b','IV1_20':'IV1a IV1b',
 'VR1':'TV1a IV1a','VR60':'TV60 IV60','S5':'bm0 bm1 bm2 op0 op1 op2 inv0 inv1 inv2',
 'FF3':'MKT SMB_L HML_L','FF5':'MKT S5 HML_L RMW_L CMA_L','CAR4':'FF3 FF3 FF3 MOM'
}
def split(k,w=1.):
    if k not in components:return [(k,w)]
    names=components[k].split()
    return [item for name in names for item in split(name,w/len(names))]
def vectors(k,t):
    target=L.loc[t].to_numpy()
    rf=h.loc[t,'RF'].to_numpy()
    if k=='SPTR':
        asset=px.loc[t,k].to_numpy()
        stocks=[(asset,1.)]
    else:
        asset=h.loc[t,k].to_numpy()
        stocks=[(parts.loc[t,j].to_numpy(),wt) for j,wt in split(k)] if k in components else [(asset,1.)]
    check(asset,sum(leg*w for leg,w in stocks))
    gross=target*asset+(1-target)*rf-np.maximum(target-1,0)*.01/12
    ratio=target[:-1]/(1+gross[:-1])
    reset=np.r_[0.,sum(w*np.abs(target[1:]-ratio*(1+leg[:-1])) for leg,w in stocks)]
    return gross,target,reset
def expense(proxy,t,l,reset,full=False):
    f=terms.loc[proxy].loc[t]
    # Alternative: omit the division by two only in the French (2008) years.
    c=f.commission.to_numpy()*(np.where(t.str[:4].astype(int)<=2006,2.0,1.0)) if full else f.commission.to_numpy()
    return (l*f.turnover.to_numpy()+reset)*(f.halfspread.to_numpy()+c)
base=read('main_portfolios','code',out)
records=[]
paths={}
for k,q in policies.iterrows():
    t=L.loc[q.start:].index
    gross,l,reset=vectors(k,t)
    tc=expense(k,t,l,reset)
    bg,bd=performance(px.loc[t,'BRKA'].to_numpy())
    cases={'zero':tc*0,'base':tc,'double':tc*2,'full_commission_pre2007':expense(k,t,l,reset,True)}
    if k in ('TV1_20','IV1_20'):
        cases['decile_proxy']=expense(k.split('_')[0],t,l,reset)
    for label,charge in cases.items():
        growth,dd=performance(gross-charge)
        if label=='base':check([growth,dd,bg,bd],base.loc[k,['Base','DD','brk','BRK_DD']].to_numpy(float))
        records.append([k,q.start,len(t),label,charge.mean()*120000,growth,bg,dd,bd,int(growth>=bg),int(growth>=bg and dd>=bd)])
    paths[k]=pd.Series(gross-tc,index=t)
c=pd.DataFrame(records,columns='code start months scenario annual_trading_bp cagr brk dd brk_dd match both'.split())
for label,expected in [('zero',(4,12,8)),('base',(4,11,5)),('double',(1,6,3)),('full_commission_pre2007',(4,11,5))]:
    sub=c[c.scenario==label]
    result=int(sub.loc[sub.start<'2006-01','match'].sum()),int(sub.loc[sub.start>='2006-01','match'].sum()),int(sub.both.sum())
    print(label,'early, late and joint:',result)
    if expected is not None:assert result==expected
assert len(c)==118
assert set(c.loc[(c.scenario=='decile_proxy') & (c.both==1),'code'])=={'TV1_20'}
for case in ['base','full_commission_pre2007']:
    assert len(c[c.scenario==case])==29
narrow=c[c.scenario=='full_commission_pre2007'].set_index('code')
bcost=c[c.scenario=='base'].set_index('code')
assert (narrow.annual_trading_bp>bcost.annual_trading_bp).sum()==17

# Table 2 uses a common exposure schedule from each strategy's own entry date.
assert [round(v,3) for v in (L.mean(), L.max(), L.min(), L.loc['2006-03':].mean())]==[1.157,1.307,0.881,1.126]
assert L[L<1].index.equals(L.loc['2025-03':].index)
assert ledger.loc[2025,'F_signal']==176000 and eligible.max()==2024
one=base.One>=base.brk
funded=base.Base>=base.brk
assert len(base)==29 and one.sum()==5 and funded.sum()==15 and funded[one].all()
mom_gap=narrow.loc['MOM66','cagr']-narrow.loc['MOM66','brk']
assert round(mom_gap,2)==0.03
print(f'L1 mean {L.mean():.3f}, peak {L.max():.3f}, matches at 1x {one.sum()} and L1 {funded.sum()}, full-commission MOM66 lead {mom_gap:.5f} pp')
print(c[c.scenario=='decile_proxy'].to_string(index=False))
save(c,'cost_sensitivity')

# 3. Keep the original entry dates, truncate at *each* eligible December.
# One index observation per distinct date. Require 12 months for inclusion.
indices={}
for start in sorted(set(policies.start)):
    dates=L.loc[start:].index
    g,l,reset=vectors('SPTR',dates)
    indices[start]=pd.Series(g-expense('MKT',dates,l,reset),index=dates)
td=L.loc['2014-04':].index
values=[];stock=.9;cash=.1
for date in td:
    if date.endswith('-01'):
        nav=stock+cash
        stock=.9*nav
        cash=.1*nav
    stock*=1+px.at[date,'SPY']
    cash*=1+h.at[date,'RF']
    values.append(stock+cash)
trust=pd.Series(values,index=td)
yr=[]
for end in L.index[L.index.str.endswith('-12')]:
    idx_wins=[];ret=[];joint=[]
    for start,r in indices.items():
        x=r.loc[:end]
        if len(x)<12:continue
        br=performance(px.loc[x.index,'BRKA'].to_numpy())[0]
        no_loan=performance(px.loc[x.index,'SPTR'].to_numpy())[0]
        scaled=performance(x.to_numpy())[0]
        if start>='2006-01':idx_wins.append((int(no_loan>=br),int(scaled>=br)))
    for k,r in paths.items():
        x=r.loc[:end]
        if len(x)<12:continue
        br,bd=performance(px.loc[x.index,'BRKA'].to_numpy())
        cr,dd=performance(x.to_numpy())
        ret.append(int(cr>=br))
        joint.append(int(cr>=br and dd>=bd))
    if not ret:continue
    tr=trust.loc[:end]
    tn,tg,tb,gap=[np.nan]*4
    if len(tr)>=12:
        tn=len(tr);tg=100*(tr.iloc[-1]**(12/tn)-1)
        tb=performance(px.loc[tr.index,'BRKA'].to_numpy())[0]
        gap=tg-tb
    n=len(idx_wins)
    yr.append([end,len(ret),sum(ret),sum(joint),n,sum(x[0] for x in idx_wins) if n else np.nan,
               sum(x[1] for x in idx_wins) if n else np.nan,tn,tg,tb,gap])
d=pd.DataFrame(yr,columns='end rules matches both later_starts index_1x index_L1 trust_n trust_cagr trust_brk trust_gap_pp'.split())
assert d.loc[d.end>='2020-12','later_starts'].eq(6).all()
assert d.loc[d.end>='2020-12','index_1x'].tolist()==[5,5,0,5,5,5]
assert d.loc[d.end>='2020-12','index_L1'].tolist()==[6,6,3,6,6,6]
print(d.tail(10).to_string(index=False))
save(d,'endpoint_sensitivity')

# 4. Outlier and study weighting in the paired publication comparisons.
pub=read('publication',None,out)
summaries=[]
for years in (0,5,10):
    x=pub.loc[pub.years==years].set_index('code')
    x=x[['premium_pre','premium_post','delta_premium']].dropna()
    grouped=x.groupby(policies.study).mean()
    for label,u in [('rules',x),('omit_BMXOP',x.drop(index='BMXOP',errors='ignore')),('studies',grouped)]:
        summaries.append([years,label,len(u),u.premium_pre.mean(),u.premium_post.mean(),u.delta_premium.mean(),
                          u.premium_pre.median(),u.premium_post.median(),u.delta_premium.median(),int((u.delta_premium<0).sum())])
s=pd.DataFrame(summaries,columns='years unit n pre_mean post_mean mean_change pre_median post_median median_change declines'.split())
print(s.to_string(index=False))
save(s,'publication_sensitivity')
print('Verified sensitivity results and wrote four diagnostics.')

