"""Independent checks of the input cost schedule and all Table F1 cells."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parent
def read(name, index='month', folder='inputs'):
    return pd.read_csv(root/folder/(name+'.csv'), index_col=index, float_precision='round_trip')

def equal(a, b, label):
    np.testing.assert_allclose(a,b,atol=2e-10,rtol=0,err_msg=label)

def check_inputs():
    months = pd.period_range('1989-07','2025-12',freq='M').astype(str)
    sched = read('trading_inputs',None).set_index(['code','month'])
    other = read('other_inputs').loc[months]
    assert len(sched)==30*438 and sched.index.is_unique
    assert np.isfinite(sched.values).all() and (sched.values>=0).all()
    market = sched.loc['MKT'].loc[months]
    median = pd.DataFrame({k:sched.loc[k].halfspread for k in 'PE BM CF AG BETA DP'.split()}).loc[months].median(axis=1)
    equal(market.halfspread,median,'broad stock proxy')
    equal(market.turnover,.021*2/12,'market turnover')
    equal(other.turnover,market.turnover,'index turnover')
    equal(other.unit_fee,market.halfspread+market.commission,'index fee')
    equal(sched.loc['MOM66'].turnover,2/6,'cohort turnover')
    for m,c in zip(months,market.commission):
        y=int(m[:4])
        if y>=2007:equal(c,(5 if y<2010 else 3 if y<2020 else 1)/10000,m)
    for k in sched.index.unique('code'):
        equal(sched.loc[k].loc[months].commission,market.commission,k)
    print('30 schedules x 438 months and all benchmark charges checked.')
    return months,sched,other

def verify_sources(months,sched):
    proxy=read('proxy_months',None)
    grid=read('proxies','code')
    fr=read('french_2008','year')
    assert len(proxy)==22*438 and not proxy.duplicated(['code','month']).any()
    assert (proxy['id']==proxy.code.map(grid['id'])).all()
    commission=[]
    for m in months:
        y=int(m[:4])
        if y<=2006:
            a=fr.loc[y]
            x=a.revenue_per_volume_bp*(a.exchange_USDbn+a.OTC_USDbn)/(2*a.total_USDbn)
        else:x=5 if y<=2009 else 3 if y<=2019 else 1
        commission.append(x/10000)
    equal(commission,sched.loc['MKT'].loc[months].commission,'one-way commission')
    u=proxy.pivot(index='month',columns='code',values='turnover').loc[months]
    spread=proxy.pivot(index='month',columns='code',values='hierarchy').loc[months]/2
    assert u.shape==(438,22) and u.min().min()>0 and spread.notna().all().all()
    hs=spread/u
    u['MKT']=.021*2/12
    spread['MKT']=u.MKT*hs['PE BM CF AG BETA DP'.split()].median(axis=1)
    u['M6']=2/6
    spread['M6']=u.M6*hs.MOM66
    # Repeating a component gives it another equal share.
    mapping=dict(MOM66='M6',SMB_L='SIZE',HML_L='HML',RMW_L='RMW',CMA_L='CMA',QUAL='RMW',
                 FF3='MKT SIZE HML',FF5='MKT SIZE HML RMW CMA',CAR4='MKT SIZE HML MOM',BMXOP='BM5 OP5',
                 TV1='TV10',IV1='IV10',VR1='TV10 IV10',IV1_20='IV5',TV1_20='TV5',
                 TV60='TV10 ALT10',IV60='IV10 ALT10',VR60='TV10 ALT10 IV10 ALT10',
                 IV60_20='IV5 ALT5',TV60_20='TV5 ALT5')
    for k in sched.index.unique('code'):
        w=mapping.get(k,k).split()
        a=sched.loc[k].loc[months]
        vol=u[w].mean(axis=1)
        equal(a.turnover,vol,'turnover '+k)
        equal(a.halfspread,spread[w].mean(axis=1)/vol,'half-spread '+k)
    print('All 13,140 strategy-month cost inputs traced to archived proxies and commission assumptions.')

def verify_f1(sched):
    ref='exhibits' if (root/'exhibits').is_dir() else 'tables'
    table=read('table_30',None,ref)
    assert len(table)==6
    prices=read('fmp_levels').pct_change(fill_method=None)
    returns=read('research_returns')
    returns['SPY']=prices.SPY
    p=returns.loc['2006-03':'2025-12']
    assert len(p)==238
    x=read('sleeves').loc[p.index]
    l1=read('exposure','month','results').loc[p.index,'B_L1'].clip(upper=3)
    def cagr(r):
        assert len(r)==238 and np.isfinite(r).all() and r.min()>-1
        return 100*((1+r).prod()**(12/len(r))-1)
    assert round(cagr(prices.BRKA.loc[p.index]),2)==11.52
    print('Asset scale | mean gross turnover (%) | annual bp spread commission reset | interest trading | CAGRs at 0/1/2 times trading cost')
    for row in table.itertuples(index=False,name=None):
        k,scale=row[:2]
        target=l1 if scale=='L1' else pd.Series(1.2,index=p.index)
        fees=sched.loc['MKT' if k=='SPY' else k].loc[p.index]
        ir=(target-1).clip(lower=0)*(p.RF+.01/12)
        g=target*p[k]+(1-target).clip(lower=0)*p.RF-ir
        legs=[x.TV1a,x.TV1b] if k=='TV1_20' else [p[k]]
        drift=sum((target-(target*(1+r)/(1+g)).shift()).abs() for r in legs)/len(legs)
        drift.iloc[0]=0
        pieces=[fees.turnover*target*fees.halfspread,fees.turnover*target*fees.commission,
                drift*(fees.halfspread+fees.commission)]
        cost=sum(pieces)
        bp=lambda arr: arr.mean()*120000
        values=[bp(ir),bp(cost)]+[cagr(g-j*cost) for j in (0,1,2)]
        assert [round(v,2) for v in values]==list(row[2:]),(row,values)
        print(k,scale,*('%0.2f'%v for v in [100*fees.turnover.mean(),*map(bp,pieces),*values]))
    print('All 30 numeric cells in Table F1 agree to published precision.')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--sources',action='store_true',help='read the archived proxy-month and French tables')
    parser.add_argument('--f1',action='store_true',help='read monthly asset returns and rebuilt L1 to verify the six rows')
    args=parser.parse_args()
    months,sched,other=check_inputs()
    if args.sources:verify_sources(months,sched)
    if args.f1:verify_f1(sched)

