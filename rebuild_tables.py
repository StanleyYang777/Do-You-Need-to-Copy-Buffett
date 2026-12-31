"""Rebuild the 25 numerical tables from the full local results, without the paper text."""
from pathlib import Path
import csv
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parent
if not (ROOT/'results/trust.csv').is_file():
    raise SystemExit('Rebuild full results including the local MSCI export first. See DATA.md.')
tables=[]
def tbl(h,rows,*args,**kwargs):
    tables.append([h]+rows)
def f(x,d=2):return ('—' if pd.isna(x) else f'{x:.{d}f}'.replace('-','−'))
def pct(x):return f(x)+'%'
def signed(x):return f'{x:+.2f}'.replace('-','−')
def vv(x):return str(int(x)) if pd.notna(x) else '—'
def load(k):return pd.read_csv(ROOT/'results'/(k+'.csv'))
port=load('main_portfolios')
K=port.code.tolist()
rules=pd.read_csv(ROOT/'inputs'/'strategies.csv').set_index('strategy')
S=load('periods').set_index(['code','start','end','model']).sort_index()
D=load('publication')
W=load('rolling_counts').set_index(['code','start','years','model']).sort_index()
H=load('hindsight').set_index(['code','first','last','model']).sort_index()
avg=load('fixed_mean').set_index(['code','start','end']).sort_index()
def z(k,t='2006-01',m='Base',end='2025-12'):return S.loc[(k,t,end,m)]
def win(k,t='2006-01',m='Base',y=10):return W.loc[(k,t,y,m)]
def early(k,y1=1970,y2=1989,m='Base'):return H.loc[(k,y1,y2,m)]
def fmt(*rates):return [f(v) for v in rates]
def cash(v):return f'${v:,.0f}'
names=['High earnings/price','Low beta','High dividend yield','High book/market','Small stocks','Small, style balanced','Value, size balanced','Market, size, value','Six-month winners','High cash flow/price','12–2 winners','FF3 plus momentum','Low volatility, 1m','Low residual risk, 1m','Both measures, 1m','Low vol., 1m, 20%','Low residual, 1m, 20%','Low asset growth','Gross profitability','High operating profit','Low investment','Five long sleeves','Value and profit','Low volatility, 60d','Low residual risk, 60d','Both measures, 60d','Low vol., 60d, 20%','Low residual, 60d, 20%','High quality']
name=dict(zip(K,names))
starts=sorted(set(port.start))
periods=[('1996-01','2005-12'),('2006-01','2015-12'),('2016-01','2025-12'),('2006-01','2025-12')]
def period(t,end):return t[:4]+'–'+end[:4]

rows=[]
for y1,y2 in [(1970,1989),(1990,2005),(2006,2025)]:
 a=early('CRSP_SP',y1,y2)
 rows.append([str(y1)+'–'+str(y2),f(a.mean_L,2)+'×',f(a.brk),f(early('CRSP_SP',y1,y2,'One').cagr),f(a.cagr)]+[str(sum(early(k,y1,y2,m).gap>=0 for k in K))+'/29' for m in ['One','Free','Base','High']])
tbl(['Period','Mean L1','BRK','S&P\n1×','S&P\nL1','Rules\n1×','L1\nFree','L1\n+100','L1\n+300'],rows,[1.01,.79,.61,.61,.62,.62,.62,.62,.62],10.25,2.8)
rows=[]
for k,label in [('CRSP_SP','S&P 500'),('HML_L','HML long side'),('BM','High book-to-market')]:
 rows.append([label]+[f(early(k,m=m).cagr) for m in ['One','Free','Bills','Base','High']])
tbl(['Portfolio','1×','L1 free','L1 bills','L1 +100','L1 +300'],rows,[2.15,.68,.8,.8,.8,.8],10.4,2.65)
tbl(['Series','First usable date','Source and treatment'],[
['Berkshire and U.S. market','1970-01','Annual reports for BRK. Goyal’s monthly S&P series.'],
['Long-only research series','1968-01','French, Global-q and AQR. French supplies U.S. stocks and bills.'],
['BRK.A and BRK.B','1980-03 / 1996-05','FMP closing prices. Class B enters only in market equity.'],
['S&P 500 total return','1988-02','FMP index returns. Financing tests start in July 1989.'],
['SPY and QQQ','1993-02 / 1999-04','FMP dividend-adjusted prices, first full month.'],
['MSCI ACWI All Cap','2008-01','MSCI month-end levels, gross total return in U.S. dollars.']
],[1.82,1.45,3.4],9.65,1.95,left=[1,2])

def mainTable(portion,div):
 rows=[]
 for q in portion.itertuples():
  rows.append([name[q.code],q.start,q.n]+fmt(q.brk,q.One,q.F110,q.F120,q.Base,q.High,q.same_SPTR))
 tbl(['Portfolio','Start','N','BRK.A','1×','1.10×','1.20×','L1\n+100','L1\n+300','S&P\nL1'],rows,[1.75,.74,.38,.61,.49,.51,.51,.53,.53,.54],9.4,2.45,left=[1],div=div)
mainTable(port.iloc[:12],[6,9,10,11,12])
rows=[]
for t,label in [(0,'All available months'),(5,'Five years on each side'),(10,'Ten years on each side')]:
 q=D[D.years==t];rows.append([label,len(q),f(q.premium_pre.mean()),f(q.premium_post.mean()),int((q.delta_premium<0).sum()),int((q.delta_abs<0).sum())])
tbl(['Comparison','Rules','Before\n(pp)','After\n(pp)','Smaller\npremium','Lower\nCAGR'],rows,[2.1,.55,.79,.79,1.01,.9],9.8,1.85)

mainTable(port.iloc[12:],[6,7,8,12,17])


rows=[]
for t,e in periods:
 x=z('SPY',t,'Base',e)
 rows.append([period(t,e),f(x.brk),f(x.mean_L,3)+'×']+[f(z('SPY',t,m,e).cagr) for m in ['One','F110','F120']]+[f(avg.loc[('SPY',t,e),'fixed_at_mean']),f(x.cagr)])
tbl(['Period','BRK.A','Mean L1','SPY\n1×','Fixed\n1.10×','Fixed\n1.20×','Fixed at\nmean L1','Variable\nL1'],rows,[1.04,.7,.82,.65,.71,.71,.87,.86],10.15,2.95,div=[4])
rows=[]
for t,e in periods:
 x=z('SPY',t,'Base',e)
 rows.append([period(t,e),f(x.brk)]+[f(z('SPY',t,m,e).cagr) for m in ['Bills','Base','High','Spread500']]+[f(x.brk_dd),f(x.dd)])
tbl(['Period','BRK.A','L1\nBills','L1\n+100','L1\n+300','L1\n+500','BRK.A\nMDD','L1 +100\nMDD'],rows,[1.08,.72,.68,.71,.71,.71,.8,.86],10.15,2.85,div=[4])
rows=[]
for m,label in [('One','SPY, no borrowing'),('F110','SPY, fixed 1.10×'),('F120','SPY, fixed 1.20×'),('Base','SPY, variable L1')]:
 q=win('SPY',m=m);w=z('SPY',m=m)
 rows.append([label,cash(w.wealth_10000),f(w.dd),vv(q.match),vv(q.both)])
tbl(['Strategy','Final wealth','MDD (%)','Return matches','Both tests'],rows,[1.9,1.16,.9,1.28,1.0],10.05,2.35,strong=[4])


t='2014-04'
u=z('SPY90',t,'One')
rows=[['Berkshire Hathaway',f(u.brk),f(u.brk_dd),cash(u.brk_10000),'—']]
for k,lab in [('SPY','100% SPY'),('SPY90','90% SPY, 10% bills'),('SP90','90% S&P index, 10% bills')]:
 r=z(k,t,'One')
 rows.append([lab,f(r.cagr),f(r.dd),cash(r.wealth_10000),signed(r.gap)])
tbl(['Investment','CAGR (%)','MDD (%)','Final wealth','Gap (pp)'],rows,[2.3,.94,.95,1.15,.9],10.5,3.0,strong=[3])
rows=[]
for t in ['2014-03','2014-04','2014-05']:
 q=z('SPY90',t,'One');w=z('SPY',t,'One')
 rows.append([t,int(q.n),f(q.brk),f(w.cagr),f(q.cagr),signed(q.gap)])
tbl(['Start','Months','BRK.A','SPY','90/10','90/10 gap (pp)'],rows,[1,.78,.8,.81,.8,1.3],10.45,2.85,strong=[2])
rows=[]
for k,lab in [('SPY','100% SPY'),('SPY90','90% SPY, 10% bills'),('SP90','90% S&P index, 10% bills')]:
 q=win(k,'2014-04','One')
 rows.append([lab,vv(q.n),vv(q.match),vv(q.near1),vv(q.both),f(q.median_gap)])
tbl(['Investment','Starts','Match','Pass','Both','Median gap (pp)'],rows,[2.25,.6,.72,.58,.58,1.44],10.1,2.6,strong=[2])
rows=[]
for k,label in [('ALLCAP','MSCI ACWI All Cap'),('SPTR','S&P 500 total return'),('SPY','SPY'),('SPY90','90% SPY, 10% bills'),('QQQ','QQQ')]:
 t='2008-01'
 rows.append([label]+[f(z(k,t,m).cagr) for m in ['One','F120','Base','High']]+[f(z(k,t,m).dd) for m in ['One','Base']])
tbl(['Portfolio','1×','1.20×','L1 +100','L1 +300','1× MDD','L1 MDD'],[['Berkshire Hathaway',f(z('SPY','2008-01').brk),'—','—','—',f(z('SPY','2008-01').brk_dd),'—']]+rows,[1.86,.58,.61,.73,.73,.81,.81],10,2.35,div=[2],strong=[2])
rows=[]
for t,e in [('1999-04','2025-12'),*periods[1:3],('2022-01','2022-12')]:
 b=z('QQQ',t,'One',e);u=z('SPY',t,'One',e)
 rows.append(['Apr. 1999–Dec. 2025' if t=='1999-04' else ('2022' if t=='2022-01' else period(t,e))]+fmt(b.brk,u.cagr,b.cagr,b.brk_dd,b.dd))
tbl(['Period','BRK.A','SPY','QQQ','BRK.A MDD','QQQ MDD'],rows,[1.71,.72,.72,.72,1.16,1.05],10.1,2.35,div=[2,4])

holdings=['Highest 30% by earnings/price','Lowest 20% by market beta','Highest 30% by dividend yield','Highest 30% by book/market','Smallest 30% by market value','Three small-stock value groups, equally weighted','High book/market, half small and half big','Market, SMB_L and HML_L, one third each','Top 10% over months −7 to −2, six cohorts','Highest 30% by cash flow/price','Winners over −12 to −2, half small and half big','Three FF3 sleeves and MOM, one fourth each','Lowest decile of prior-month volatility','Lowest decile of prior-month residual volatility','Equal parts TV1 and IV1','Equal parts first two TV1 deciles','Equal parts first two IV1 deciles','Bottom 30% by growth in total assets','Top decile of gross profit/assets','High operating profitability, size balanced','Low investment, size balanced','Market, small, value, profit and investment','Top book/market and profit quintiles jointly','Lowest decile of 60-day variance','Lowest decile of 60-day residual variance','Equal parts TV60 and IV60','Lowest quintile of 60-day variance','Lowest quintile of 60-day residual variance','High quality, half small and half big']
rows=[];dr=D[D.years==0].set_index('code')
for k,h in zip(K,holdings):
 row=[k,rules.at[k,'event'],h]
 row+=fmt(dr.at[k,'premium_pre'],dr.at[k,'premium_post']) if k in dr.index else ['—','—']
 rows.append(row)
tbl(['Code','Event','Holdings','Before','After'],rows,[.82,.73,3.71,.61,.57],9.55,1.55,left=[1,2],div=[6,13,18,20,24,29])


ledger=load('leverage_ledger').set_index('fy');filings=pd.read_csv(ROOT/'inputs'/'disclosures.csv').set_index('fy')
rows=[]
for yr in [1969,1974,1988,2000,2004,2008,2015,2021,2024]:
 q=ledger.loc[yr]
 rows.append([yr]+[f'{v:,.1f}' for v in [q.F_signal,q.DP_min,q.pool_cash_hi,q.E]]+[f(q.L1,3),filings.at[yr,'B_L1'] if yr>=1988 else '—'])
tbl(['Year','Float','Debt','Cash','Equity','Raw L1','First use'],rows,[.57,.98,.9,1,1,.79,.83],9.95,1.8,div=[3,9])
rows=[]
for key,label in [('L1','Parent and insurers, net'),('L2','Group financing, net'),('L3','Group financing, gross'),('L4','Group liabilities less cash'),('L5','L1 with book equity'),('L1H','Higher parent estimate'),('L1I','Add investment deferred tax'),('L1N','Add net deferred tax')]:
 u=z('SPY',m='B_'+key)
 rows.append([key,label,'—' if key in ['L1I','L1N'] else f(early('CRSP_SP',m='A_'+key).cagr),f(u.mean_L,3),f(u.cagr),f(u.dd)])
tbl(['Rule','Financing measure','Early\nCAGR','Late\nmean L','Late\nCAGR','Late\nMDD'],rows,[.59,2.4,.83,.81,.75,.75],10.05,1.9,left=[1],strong=[1],div=[6])

def windowTable(sel,flag,div):
 rows=[]
 for k in sel:
  t=rules.at[k,'start'];u='2006-01' if flag else t
  r=[k,name[k],t]
  if 0<int(rules.at[k,'months'])<120:r+=['0']+['—']*5
  else:
   q=win(k,u);r+=[vv(q[h]) for h in ['n','match','near1','within1','both','pass_dd']]
  rows.append(r)
 tbl(['Code','Portfolio','Eligible','N','Match','Pass','±1','Both','Pass\n+ DD'],rows,[.82,1.87,.77,.38,.52,.45,.38,.44,.52],9.35,1.43,left=[1,2],div=div)
windowTable(K[:12],True,[6,9])
windowTable(K[12:],False,[6,7,8,12,17])


rows=[]
fixed=['SPY','SPY90','MKT','SPTR','QQQ']+K[:17]
for k in fixed:
 t='2006-03';rr=[{'MKT':'US market','SPTR':'S&P TR','SPY90':'90/10 SPY'}.get(k,k)]
 for m in ['One','Base','F120']:
  u=z(k,t,m);q=win(k,t,m)
  rr+=fmt(u.cagr,u.dd)+([vv(q.match)] if m=='Base' else [])+[vv(q.both)]
 rows.append(rr)
tbl(['Portfolio','1×\nRet.','1×\nDD','1×\nBoth','L1\nRet.','L1\nDD','L1\nMatch','L1\nBoth','1.20×\nRet.','1.20×\nDD','1.20×\nBoth'],rows,[1.02,.52,.62,.42,.49,.61,.55,.44,.55,.62,.47],9.45,1.70,div=[6,18],strong=[21])
rows=[]
for t,y in [('2006-01',5),('2006-01',10),('2006-01',15),('2006-01',20),('1993-02',30)]:
 u=win('SPY',t,y=y);rows.append([t,y,vv(u.n),vv(u.match),vv(u.near1),vv(u.both),f(u.median_gap)])
tbl(['First start','Years','N','Match','Pass','Both','Median gap (pp)'],rows,[1.06,.7,.66,.87,.73,.68,1.6],9.9,2.05,div=[5])

rows=[]
for t in starts:
 q=z('SPTR',t)
 rows.append([t,int(q.n),f(q.brk),f(q.mean_L,3)]+[f(z('SPTR',t,m).cagr) for m in ['One','Base']]+([f(z('SPY',t,m).cagr) for m in ['One','F120','Base']] if t>='1993-02' else ['—']*3)+[f(z('MKT',t).cagr)])
tbl(['Start','N','BRK.A','Mean\nL1','S&P\n1×','S&P\nL1','SPY\n1×','SPY\n1.20×','SPY\nL1','U.S.\nL1'],rows,[.78,.41,.62,.62,.61,.61,.61,.63,.61,.61],9.75,2.05,div=[7])
rows=[]
annual=load('available_decades')
for year,q in annual.groupby('first'):
 rows.append([str(year)+'–'+str(int(q.iloc[0]['last'])),q.jan_start.nunique(),len(q),int((q.gap>=0).sum()),int((q.gap>=-1).sum())])
tbl(['Period','January starts','Rule-period pairs','Matches','Passes'],rows,[1.3,1.42,1.5,1.0,1.03],10.15,2.25)
rows=[]
boot=load('bootstrap').set_index(['years_per_block','model'])
for length in [1,3,5]:
 line=[str(length)+' year'+('s' if length>1 else '')]
 for m in ['One','Fixed120','L1']:
  q=boot.loc[(length,m)]
  line.append(f(q.p025)+' to '+f(q.p975))
 rows.append(line)
tbl(['Block length','1×','Fixed 1.20×','Variable L1'],rows,[1.25,1.5,1.56,1.56],10.05,2.15)

rows=[]
for k,m,lab in [('SPY','Base','SPY at L1'),('TV1_20','Base','TV1_20 at L1'),('TV1_20','F120','TV1_20 at 1.20×')]:
 q=z(k,'2006-03',m);rows.append([lab]+fmt(q.cost_bp,q.zero_tc,q.cagr,q.double_tc))
tbl(['Portfolio','Cost (bp/yr)','Zero cost','Base cost','Twice cost'],rows,[1.77,1.19,1.05,1.04,1.12],10,2.1)

assert len(tables)==25
out=ROOT/'rebuilt_tables'
out.mkdir(exist_ok=True)
for i,rows in enumerate(tables,1):
    name=f'table_{i:02d}.csv'
    clean=[[str(x).replace('−','-').replace('\n',' ') for x in row] for row in rows]
    with (out/name).open('w',encoding='utf-8-sig',newline='') as handle:
        csv.writer(handle).writerows(clean)
    with (ROOT/'tables'/name).open(encoding='utf-8-sig',newline='') as handle:
        published=list(csv.reader(handle))
    if clean!=published:
        print('Mismatch in',name)
        for j,(u,v) in enumerate(zip(clean,published)):
            if u!=v: print('First difference at row',j+1,u,v); break
        raise SystemExit(1)
print('Matched all 25 numerical tables against the reference CSVs.')
