"""Rebuild and compare the 34 published panels at displayed precision."""
from pathlib import Path
import re, csv
import pandas as pd
import numpy as np
tables=[]
page=1
_caption=''
def cap(txt):
 global _caption
 _caption=txt
sub=cap
def tbl(header,rows,*args,**kwargs):
 values=[[str(c) for c in row] for row in [header]+rows]
 assert all(len(h)==len(header) for h in values)
 tables.append((page,_caption,values))
def f(x,d=2):return ('—' if pd.isna(x) else f'{x:.{d}f}'.replace('-','−'))
def pct(x):return f(x)+'%'
def signed(x):return f'{x:+.2f}'.replace('-','−')
def vv(x):return str(int(x)) if pd.notna(x) else '—'
import csv
ROOT=Path(__file__).resolve().parent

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
starts=sorted(set(port.start))
periods=[('1996-01','2005-12'),('2006-01','2015-12'),('2016-01','2025-12'),('2006-01','2025-12')]
def period(t,end):return t[:4]+'–'+end[:4]
def countstr(a,b):return f'{int(a)}/{int(b)}'
def rng(a,b):return a+'–'+b
def hrow(k,y1,y2):return early(k,y1,y2)
def rn(x):return str(int(x))
def span(k):return rules.at[k,'start']
def workrows():return [q for q in port.itertuples()]
LGR=load('leverage_ledger').set_index('fy')
disclosures=pd.read_csv(ROOT/'inputs'/'disclosures.csv').set_index('fy')
AH=load('early_dates')
fixed=load('fixed_menus')
PRED=load('dated_premiums')
ALL=load('all_decades')
code_list='PE BETA DP BM SIZE SMB_L HML_L FF3 MOM66 CF MOM CAR4 TV1 IV1 VR1 TV1_20 IV1_20 AG GPA RMW_L CMA_L FF5 BMXOP TV60 IV60 VR60 TV60_20 IV60_20 QUAL'.split()
assert K==code_list
assert len(ALL)==29 and ALL.eligible_decades.sum()==4164 and ALL.eligible_decades.gt(0).sum()==23
assert sum((port.Base>=port.brk)&(port.DD>=port.BRK_DD))==5 and sum((port.Base>=port.brk)&(port.DD>=port.BRK_DD)&(port.n<120))==4
assert len(AH)==10 and len(PRED)==77
page+=1
cap('Table 1. How many of the 29 portfolios matched Berkshire?')
sub('Panel A. All portfolios available at the start of each period')
rows=[]
for y1,y2 in [(1970,1989),(1990,2005),(2006,2025)]:
 u=early('PE',y1,y2)
 rows.append([f'{y1}–{y2}',f(u.mean_L,3),f(u.brk)]+[countstr(sum(early(k,y1,y2,mode).gap>=0 for k in K),29) for mode in ['One','Free','Bills','Base','High']])
tbl(['Years','Mean L1','BRK (%)','1×','L1 free','L1 bills','L1 +100','L1 +300'],rows,[1.06,.83,.89,.63,.72,.75,.81,.81],10.1,3.2)
sub('Panel B. The two exceptions with free loans, January 1970–December 1989')
rows=[]
for k,label in [('HML_L','Size-balanced value (HML_L)'),('BM','High book-to-market (BM)')]:
 rows.append([label]+[f(early(k,m=mo).cagr) for mo in ['One','Free','Bills','Base','High']])
tbl(['Portfolio','1×','L1 free','L1 bills','L1 +100','L1 +300'],rows,[2.52,.62,.78,.78,.9,.9],10.2,3)

def primary_table(part,label):
 idx=0 if part=='A' else 12
 rows=[]
 for t in port.iloc[:12 if part=='A' else 29].iloc[idx:].itertuples():
  rows.append([t.code,t.start,t.n]+fmt(t.brk,t.One,t.F110,t.F120,t.Base,t.High,t.DD,t.BRK_DD))
 tbl(['Code','Start','M','BRK.A','1×','1.10×','1.20×','L1\n+100','L1\n+300','L1\nMDD','BRK.A\nMDD'],rows,[.88,.76,.4,.64,.54,.56,.57,.59,.58,.65,.68],9.55,2.35,left=[1],div=([6,9,10,11,12] if part=='A' else [6,7,8,12,17]))
page+=1
cap('Table 2A. Portfolios eligible before 2006, from entry through December 2025')
primary_table('A','early')
page+=1
cap('Table 2B. Portfolios eligible from 2006 onward, through December 2025')
primary_table('B','late')
page+=1
cap('Table 3. Repeated investments with a fixed set of choices')
sub('Panel A. Every ten-year start available to each individual portfolio')
rows=[]
for label,part in [('First twelve',ALL.iloc[:12]),('Later seventeen',ALL.iloc[12:]),('All portfolios',ALL)]:
 ok=part[part.eligible_decades>0]
 rows.append([label,len(part),len(ok),len(part)-len(ok),f'{int(ok.eligible_decades.sum()):,}',int(ok.eligible_decades.min()),int(ok.eligible_decades.max())])
tbl(['Group','Rules','Eligible','Short','Pairs','Min. N','Max. N'],rows,[1.72,.67,.83,.67,.8,.8,.8],10.25,2.8,div=[3])
sub('Panel B. Twelve portfolios held fixed from April 1997')
rows=[]
for lo,hi in [('1997-04','2005-12'),('2006-01','2016-01'),('1997-04','2016-01')]:
 q=fixed[(fixed.menu==12)&fixed.start.between(lo,hi)]
 rows.append([rng(lo,hi),len(q),rn(q.match.median()),rn(q.both.median()),sum(q.both==0),f(q.median_gap.median())])
tbl(['Start months','N','Return','Both','Zero joint','Gap (pp)'],rows,[1.82,.57,.87,.74,1.17,1.02],10.25,2.9,div=[3])

page+=1
cap('Table 4. Changing the asset and keeping the financing rule')
sub('Panel A. Matched entry dates through December 2025')
rows=[]
for label,b in [('Table 2A',port.iloc[:12]),('Table 2B',port.iloc[12:]),('Combined',port)]:
 subb=b.drop_duplicates('start')
 rows.append([label,len(b),len(subb),countstr(sum(b.Base>=b.brk),len(b)),countstr(sum(z('SPTR',d,'One').gap>=0 for d in subb.start),len(subb)),countstr(sum(subb.same_SPTR>=subb.brk),len(subb)),countstr(sum(b.Base>b.same_SPTR),len(b))])
tbl(['Sample','Rules','Dates','Rule L1 ≥ BRK','Index 1× ≥ BRK','Index L1 ≥ BRK','Rule > index'],rows,[.91,.48,.51,1.16,1.24,1.26,1.04],9.4,2.8,div=[3])
sub('Panel B. Buying SPY for three consecutive decades')
rows=[]
for t,u in periods:
 q=z('SPY',t,'Base',u);a=avg.loc['SPY',t,u]
 rows.append([period(t,u),f(q.brk),f(q.mean_L,3)]+[f(z('SPY',t,j,u).cagr) for j in ['One','F110','F120']]+fmt(a.fixed_at_mean,q.cagr))
tbl(['Period','BRK.A','Mean L1','SPY 1×','1.10×','1.20×','At mean','L1'],rows,[1.1,.76,.84,.8,.68,.68,.88,.65],10.1,2.6,div=[4])
sub('Panel C. The price of financing SPY and the drawdown incurred')
rows=[]
for t,u in periods:
 q=z('SPY',t,'Base',u);a=avg.loc['SPY',t,u]
 rows.append([period(t,u)]+[f(z('SPY',t,j,u).cagr) for j in ['Bills','Base','High','Spread500']]+[('Below bills' if a.parity_bp=='below bills' else rn(round(float(a.parity_bp))))]+fmt(q.dd,q.brk_dd))
tbl(['Period','Bills','+100','+300','+500','Parity (bp)','L1 DD','BRK.A DD'],rows,[1.04,.58,.64,.64,.64,1.03,.78,1.02],9.95,2.7,div=[4])
page+=1
cap('Table 5. All 276 ten-year investments in SPY, February 1993–December 2025')
rows=[]
for m,lab in [('One','Unlevered'),('F110','Fixed 1.10×'),('F120','Fixed 1.20×'),('Base','L1 +100 bp'),('High','L1 +300 bp')]:
 a=win('SPY','1993-02',m)
 rows.append([lab,vv(a.match),f(100*a.match/a.n,1),vv(a.both),f(100*a.both/a.n,1),f(a.median_gap),f(a.median_ddgap)])
tbl(['SPY policy','Return','Rate (%)','Both','Rate (%)','ΔCAGR','ΔMDD'],rows,[1.33,.8,.83,.67,.85,.95,.91],10.15,2.45,div=[4])

page+=1
cap('Table 6. The trustee’s allocation and Berkshire Class A')
sub('Panel A. Investing $10,000 from April 2014 through December 2025')
b=z('SPY','2014-04','One')
rows=[['Berkshire Class A','1×',f(b.brk),'—',f(b.brk_dd),cash(b.brk_10000)]]
for j,k,lab in [('One','SPY','All SPY'),('One','SPY90','90% SPY, 10% bills'),('One','SP90','90% index, 10% bills'),('Base','SPY','All SPY'),('Base','SPY90','90% SPY, 10% bills')]:
 q=z(k,'2014-04',j)
 rows.append([lab,'1×' if j=='One' else 'L1',f(q.cagr),signed(q.gap),f(q.dd),cash(q.wealth_10000)])
tbl(['Investment','Scale','CAGR (%)','Gap (pp)','MDD (%)','Wealth'],rows,[2,.62,1,.92,.95,.98],10.25,2.65,div=[5],strong=[3])
sub('Panel B. Adjacent starting months, all ending in December 2025')
rows=[]
for t,lab in [('2014-03','Pre-release close'),('2014-04','First full month'),('2014-05','One month later')]:
 q=z('SPY90',t,'One')
 rows.append([t,lab,vv(q.n),f(q.brk),f(z('SPY',t,'One').cagr),f(q.cagr),signed(q.gap)])
tbl(['Start','Entry rule','Months','BRK.A','SPY','90/10','Gap (pp)'],rows,[.79,1.68,.79,.83,.67,.74,.92],10.05,2.55,left=[1],strong=[2])
page+=1
cap('Table 7. Does the choice of equity market change the comparison?')
sub('Panel A. The same 216 months, January 2008–December 2025')
rows=[]
for k,label in [('ALLCAP','MSCI ACWI All Cap'),('SPTR','S&P 500 total return'),('SPY','SPY'),('SPY90','90% SPY, 10% bills'),('QQQ','QQQ')]:
 q=z(k,'2008-01');b=z(k,'2008-01','One')
 rows.append([label]+fmt(b.cagr,z(k,'2008-01','F120').cagr,q.cagr,z(k,'2008-01','High').cagr,b.dd,q.dd))
tbl(['Asset','1×','1.20×','L1 +100','L1 +300','1× DD','L1 DD'],rows,[1.97,.61,.69,.79,.83,.76,.75],10.15,2.25)
sub('Panel B. QQQ with no borrowing')
rows=[]
for t,u in [('1999-04','2025-12'),*periods[1:3],('2022-01','2022-12')]:
 q=z('QQQ',t,'One',u);sp=z('SPY',t,'One',u)
 rows.append([rng(t,u)]+fmt(q.brk,sp.cagr,q.cagr,q.brk_dd,sp.dd,q.dd))
tbl(['Dates','BRK.A','SPY','QQQ','BRK.A DD','SPY DD','QQQ DD'],rows,[1.61,.76,.67,.65,.95,.84,.87],9.95,2.3,div=[2,4])

page+=1
cap('Table 8. The cost of financing an investment in SPY')
rows=[]
for m,label in [('One','SPY, no borrowing'),('Free','L1, free borrowing'),('Bills','L1, bills only'),('Base','L1, bills +100 bp'),('High','L1, bills +300 bp'),('F120','Fixed 1.20×, +100 bp')]:
 q=z('SPY',m=m)
 rows.append([label,f(q.mean_L,3),f(q.finance_bp),f(q.cost_bp),f(q.cagr),f(q.dd),cash(q.wealth_10000)])
tbl(['Policy','Mean L','Interest','Trading','CAGR','MDD','Wealth'],rows,[1.92,.76,.77,.76,.7,.73,.9],10.05,2.8,div=[2,6],strong=[4])

page+=1
cap('Table A1. Unlevered return premiums before and after each reference study')
rows=[]
for q in PRED.query('years==0').itertuples():
 rows.append([q.code,q.issue,'—' if q.pre_n==0 else rng(q.pre_start,q.pre_end),f(q.pre_premium),rng(q.post_start,q.post_end),f(q.post_premium),q.entry])
tbl(['Code','Issue','Before, inclusive','Δ pre','After, inclusive','Δ post','Entry'],rows,[.86,.93,1.57,.54,1.57,.62,.74],9.38,1.20,left=[1,2,4,6],div=[6,9,10,11,12,13,18,19,20,24,29])
page+=1
cap('Table A2. Matched horizons and the composition of the sample')
rows=[]
longcodes=PRED.query('years==10').code.unique()
for label,h,subset in [('All paired rules',0,K),('All paired rules',5,K),('Same twenty',0,longcodes),('Same twenty',5,longcodes),('Same twenty',10,longcodes)]:
 u=D[(D.years==h)&D.code.isin(subset)]
 rows.append([label,'Full' if h==0 else f'{h} years',len(u)]+fmt(u.premium_pre.mean(),u.premium_post.mean(),u.delta_premium.mean())+[sum(u.delta_premium<0),sum(u.post<u.pre)])
tbl(['Sample','Each side','N','Pre','Post','Change','Lower Δ','Lower R'],rows,[1.39,.94,.36,.56,.59,.81,.85,.85],10,2.85,left=[1],div=[3])
page+=1
cap('Table A3. The first twelve portfolios in Table 2A')
earlier=[
('PE','Nicholson (1960)','High earnings yield. French E/P, highest 30%.'),
('BETA','Black et al. (1972)','Low market beta. French BETA, lowest 20%.'),
('DP','Black and Scholes (1974)','High dividend yield. French D/P, highest 30%.'),
('BM','Stattman (1980)','High book-to-market. French BE/ME, highest 30%.'),
('SIZE','Banz (1981)','Small market capitalization. French ME, lowest 30%.'),
('SMB_L','Fama and French (1993)','One third each in small growth, small neutral, and small value in the size × BE/ME sort.'),
('HML_L','Fama and French (1993)','Half in small value and half in large value from the same sort.'),
('FF3','Fama and French (1993)','One third each in the U.S. market, SMB_L, and HML_L.'),
('MOM66','Jegadeesh and Titman (1993)','Global-q R6_6. Buy the top prior six-month return decile. Hold six overlapping cohorts for six months each.'),
('CF','Lakonishok et al. (1994)','High cash flow yield. French CF/P, highest 30%.'),
('MOM','Fama and French (1996)','French size × prior return. Average small and large winners over months t−12 through t−2.'),
('CAR4','Carhart (1997)','One fourth each in the market, SMB_L, HML_L, and MOM. Equivalently, 0.75 FF3 + 0.25 MOM.')]
later=[
('TV1','Ang et al. (2006)','Global-q Tv1. Lowest decile of the prior month’s daily return volatility.'),
('IV1','Ang et al. (2006)','Global-q Ivff1. Lowest decile of the prior month’s daily three-factor residual volatility.'),
('VR1','Ang et al. (2006)','Equal weights in TV1 and IV1.'),
('TV1_20','Ang et al. (2006)','Half in each of the lowest two Tv1 deciles.'),
('IV1_20','Ang et al. (2006)','Half in each of the lowest two Ivff1 deciles.'),
('AG','Cooper et al. (2008)','French INV. Lowest 30% of annual asset growth.'),
('GPA','Novy-Marx (2013)','Global-q GPA. Highest decile of gross profit divided by total assets.'),
('RMW_L','Fama and French (2015)','Average small and large high operating-profitability cells in French size × OP.'),
('CMA_L','Fama and French (2015)','Average small and large low investment cells in French size × INV.'),
('FF5','Fama and French (2015)','One fifth each in the market, the nine-cell small portfolio, HML_L, RMW_L, and CMA_L.'),
('BMXOP','Fama and French (2015)','One French 5 × 5 cell. Both BE/ME and OP are in their highest quintiles.'),
('TV60','Fama and French (2016)','French VAR. Lowest decile of daily return variance.'),
('IV60','Fama and French (2016)','French RESVAR. Lowest decile of residual variance.'),
('VR60','Fama and French (2016)','Half in TV60 and half in IV60.'),
('TV60_20','Fama and French (2016)','French VAR. Single lowest value-weighted quintile.'),
('IV60_20','Fama and French (2016)','French RESVAR. Single lowest value-weighted quintile.'),
('QUAL','Asness et al. (2019)','AQR U.S. quality. Average small and large high-quality excess returns and add AQR’s bill return once.')]
assert [k for k,_,_ in earlier+later]==K
def recipes(seq,pad,sz,lines):
 tbl(['Code','Reference study','History','Investment rule'],[[k,l,rules.at[k,'original_start'],r] for k,l,r in seq],[.83,1.5,.73,3.52],sz,pad,left=[1,2,3],div=lines)
recipes(earlier,2.55,9.95,[6,9])
page+=1
cap('Table A4. The seventeen portfolios in Table 2B')
recipes(later,2.0,9.75,[6,8,12,17])

page+=1
page+=1
cap('Table B1. Moving the effective month of L1 for SPY')
rows=[]
for key,lab in [('A','Next January'),('B','After disclosure'),('C','Next July'),('D','Second January')]:
 q=z('SPY',m=key+'_L1');rows.append([key,lab,f(q.mean_L,3)]+fmt(q.finance_bp,q.cagr,q.dd))
tbl(['Rule','Effective month','Mean L','Interest (bp)','CAGR (%)','MDD (%)'],rows,[.52,1.58,.86,1.12,1.03,1.03],10.3,2.65,left=[1],strong=[2])
page+=1
cap('Table B2. Adjacent twenty-year periods with all 29 rules known in advance')
rows=[]
for y in range(1968,1973):
 b=AH[AH['first']==y].set_index('model')
 a=b.loc['Base'];u=b.loc['Free']
 rows.append([str(y)+'–'+str(y+19),f(a.brk),a.leader,f(a.leader_cagr),countstr(a.matches,29),u.leader,f(u.leader_cagr),countstr(u.matches,29)])
tbl(['Period','BRK','Top +100','CAGR','Match','Top free','CAGR','Match'],rows,[1.07,.65,.87,.71,.69,.87,.71,.7],10.15,2.9,left=[2,5],strong=[3])
cap('Table B3. Financing definitions on a historical index and a traded fund')
rows=[]
for key,label in [('L1','Net parent and insurers'),('L2','Group net'),('L3','Group gross'),('L4','Adjusted group liabilities'),('L5','Book-scaled net balance'),('L1H','Upper financing estimate'),('L1I','Add investment tax'),('L1N','Add net deferred tax')]:
 u=z('SPY',m='B_'+key)
 rows.append([key,label,'—' if key in ['L1I','L1N'] else f(early('CRSP_SP',m='A_'+key).cagr),f(u.mean_L,3),f(u.cagr),f(u.dd)])
tbl(['Rule','Definition','Early CAGR','Late mean L','Late CAGR','Late MDD'],rows,[.55,2.05,1,1.01,.96,.97],9.95,2.65,left=[1],strong=[1],div=[6])

page+=1
cap('Table C1. All ten-year windows for the 29 long-only portfolios')
rows=[]
for q in ALL.itertuples():
 m=q.eligible_decades
 rows.append([q.code,q.start,q.n,m]+([vv(q.match),f(100*q.match/m,1),vv(q.both),f(100*q.both/m,1),vv(q.within1),vv(q.beat_sp),f(q.median_gap)] if m else ['—']*7))
tbl(['Code','Entry','M','N','Ret.','Ret. %','Both','Both %','±1','> S&P','Gap'],rows,[.89,.76,.45,.46,.51,.68,.53,.73,.44,.69,.58],9.55,1.0,left=[1],div=[6,9,10,11,12,13,18,19,20,24,29])
page+=1
cap('Table C2. Five-year windows from each rule’s first eligible month')
# Print the two parallel blocks in chronological order, top to bottom.
x5=load('all_five_year').set_index('code')
def piece(k):
 if k is None:return ['']*6
 u=x5.loc[k]
 return [k,u.start,vv(u.n),vv(u.match),vv(u.both),f(u.median_gap)]
rows=[piece(K[j])+piece(K[j+15] if j+15<len(K) else None) for j in range(15)]
tbl(['Code','Entry','N','Ret.','Both','Gap']*2,rows,[.91,.75,.46,.5,.53,.66]*2,9.38,2.05,left=[1,6,7],div=[9])
cap('Table C3. The 22 complete decades after the trustee letter')
rows=[]
for mode in ['One','Base']:
 for k,l in [('SPY','SPY'),('SPY90','90/10 SPY'),('SP90','90/10 index')]:
  q=win(k,'2014-04',mode)
  rows.append([l,'1×' if mode=='One' else 'L1',vv(q.n),vv(q.match),vv(q.near1),vv(q.within1),vv(q.both),f(q.median_gap)])
tbl(['Asset','Scale','N','Return','≥ −1','±1','Both','Gap (pp)'],rows,[1.36,.66,.46,.85,.65,.59,.65,.95],10.2,2.4,div=[4])
page+=1
cap('Table D1. One common period and 119 common ten-year starts')
rows=[]
for k,lab in [('SPY','SPY'),('SPY90','SPY 90/10'),('MKT','U.S. market'),('SPTR','S&P TR'),('QQQ','QQQ')]+[(k,k) for k in K[:17]]:
 t='2006-03'
 a,b,c=[z(k,t,j) for j in ('One','Base','F120')]
 aa,bb,cc=[win(k,t,j) for j in ('One','Base','F120')]
 rows.append([lab,f(a.cagr),f(a.dd),vv(aa.both),f(b.cagr),f(b.dd),vv(bb.match),vv(bb.both),f(c.cagr),f(c.dd),vv(cc.both)])
tbl(['Asset','1×\nCAGR','1×\nDD','1×\nBoth','L1\nCAGR','L1\nDD','L1\nRet.','L1\nBoth','1.20×\nCAGR','1.20×\nDD','1.20×\nBoth'],rows,[1.11,.66,.64,.49,.65,.66,.5,.53,.67,.64,.57],9.6,1.7,div=[6,18])
page+=1
cap('Table D2. Every complete SPY holding period from February 1993')
rows=[]
for h in [5,10,15,20,30]:
 q=win('SPY','1993-02','Base',h)
 rows.append([h,str(2026-h)+'-01',vv(q.n),vv(q.match),vv(q.near1),vv(q.both),f(q.median_gap),f(q.median_ddgap)])
tbl(['Years','Last entry','N','Return','≥ −1','Both','ΔCAGR','ΔMDD'],rows,[.68,1,.55,.79,.7,.64,.95,.88],10.15,2.9,left=[1])
cap('Table D3. Expanding the set of portfolios while holding dates fixed within rows')
rows=[]
for j,q in fixed.groupby('menu'):
 rows.append([j,q.start.iloc[0],len(q),f(q.match.median(),1),f(q.both.median(),1),f(q.beat_sp.median(),1),sum(q.sp_gap>=0),sum((q.sp_gap>=0)&(q.sp_ddgap>=0))])
tbl(['Rules','First entry','N','Return','Both','> S&P','Index R','Index B'],rows,[.71,.99,.52,.83,.7,.76,.9,.88],10.15,1.7,left=[1])

page+=1
cap('Table E1. Same-date alternatives through December 2025')
rows=[]
for t in starts:
 j=port[port.start==t]
 b=z('SPTR',t)
 def v0(k,mo):return f(z(k,t,mo).cagr) if k=='SPTR' or t>='1993-02' else '—'
 rows.append([t,len(j),vv(b.n),f(b.brk),f(b.mean_L,3)]+[v0(k,mo) for k in ['SPTR','SPY','SPY90'] for mo in ['One','Base']])
tbl(['Start','K','M','BRK.A','Mean L','Index\n1×','Index\nL1','SPY\n1×','SPY\nL1','90/10\n1×','90/10\nL1'],rows,[.85,.35,.47,.68,.73,.61,.62,.59,.61,.62,.63],9.45,2.45,div=[7])
page+=1
cap('Table E2. Calendar decades wholly contained in each historical period')
rows=[]
av=load('available_decades')
for (lo,hi),b in av.groupby(['first','last']):
 n1=len(b);c0=sum(b.gap>=0)
 rows.append([str(lo)+'–'+str(hi),f'{lo}–{hi-9}',b.jan_start.nunique(),n1,c0,f(100*c0/n1,1),sum(b.gap>=-1)])
tbl(['Period','Entry years','Starts','Pairs','Matches','Rate (%)','≥ −1'],rows,[1.15,1.14,.7,.69,.87,.9,.64],10.25,2.9,left=[1])
cap('Table E3. Change in the market’s CAGR gap to Berkshire, in percentage points')
a=load('bootstrap').set_index(['years_per_block','model'])
rows=[]
for y in [1,3,5]:
 rows.append([str(y)+' year'+('s' if y>1 else '')]+[f(a.at[(y,m),'p025'])+' to '+f(a.at[(y,m),'p975']) for m in ['One','Fixed120','L1']])
tbl(['Block length','No borrowing','Fixed 1.20×','Variable L1'],rows,[1.22,1.67,1.63,1.51],10.4,3.15)
page+=1
page+=1
cap('Table F1. Trading-cost sensitivity on a common sample')
rows=[]
for k,mo,label in [('SPY','Base','SPY'),('BETA','Base','BETA'),('MOM66','Base','MOM66'),('IV1','Base','IV1'),('TV1_20','Base','TV1_20'),('TV1_20','F120','TV1_20')]:
 q=z(k,'2006-03',mo)
 rows.append([label,'1.20×' if mo=='F120' else 'L1']+fmt(q.finance_bp,q.cost_bp,q.zero_tc,q.cagr,q.double_tc))
tbl(['Asset','Scale','Interest','Trading','Zero cost','Base cost','Twice cost'],rows,[1,.69,.86,.81,.96,.96,1.02],10.35,2.95,div=[6])
page+=1
cap('Table F2. What the investor paid under the baseline exposure rule')
rows=[]
for k in K:
 q=z(k,span(k));h=z(k,span(k),'High')
 rows.append([k,span(k),f(q.mean_L,3),f(q.finance_bp),f(h.finance_bp),f(q.cost_bp),f(q.zero_tc),f(q.cagr),f(q.double_tc)])
tbl(['Code','Entry','Mean L','I +100','I +300','Trading','No TC','Net','2 × TC'],rows,[.87,.73,.71,.71,.73,.73,.67,.64,.67],9.7,1.63,left=[1],div=[6,9,10,11,12,13,18,19,20,24,29])
page+=1
cap('Table F3. The observations behind the comparisons')
rows=[
['Berkshire annual','1965–2025','Annual change in per-share market value. Fiscal year transitions precede the historical tests.'],
['Annual financing','1965–2025','61 annual accounts. FY 1988 is the first fiscal year with a dated filing usable here.'],
['Research returns','1968-01–2025-12','696 common months for 29 long-only strategies, the broad market, bills, and the historical S&P portfolio.'],
['BRK.A and BRK.B','1980-03 / 1996-05','First monthly price levels. Class A measures returns. Both classes enter market equity.'],
['S&P 500 TR','1988-02','First total return from two consecutive month-ends. Financed tests begin in July 1989.'],
['Trading inputs','1989-07–2025-12','438 months per rule, with a half-spread, commission, and turnover assumption.'],
['SPY and QQQ','1993-02 / 1999-04','First full months of dividend-adjusted fund returns.'],
['MSCI ACWI All Cap','2008-01–2025-12','216 monthly gross total returns in U.S. dollars from 217 levels starting in December 2007.']]
tbl(['Series','Coverage or start','Observation and use'],rows,[1.48,1.55,3.45],10.1,2.9,left=[1,2])
td=ROOT/'rebuilt_tables'
td.mkdir(exist_ok=True)
tx=[]
for j,(num,title,rows) in enumerate(tables):
 title=re.sub(r'\s+',' ',title).strip()
 if title.startswith('Panel '):title={2:'Table 1',5:'Table 3',6:'Table 4',8:'Table 6',9:'Table 7'}[num]+' · '+title
 with open(td/f'table_{j+1:02d}.csv','w',newline='',encoding='utf-8-sig') as fcsv:
  writer=csv.writer(fcsv);writer.writerows([[v.replace('−','-').replace('\n',' ') for v in row] for row in rows])
 tx.append([j+1,num,title])
pd.DataFrame(tx,columns=['table','page','heading']).to_csv(td/'map.csv',index=False)

assert len(tx)==34
for fname in ['map.csv']+[f'table_{i:02d}.csv' for i in range(1,35)]:
 def readcsv(folder):
  with (ROOT/folder/fname).open(encoding='utf-8-sig',newline='') as fp:return list(csv.reader(fp))
 reference=readcsv('tables')
 result=readcsv('rebuilt_tables')
 if reference!=result:
  for i,(a,b) in enumerate(zip(reference,result)):
   if a!=b: raise ValueError((fname,'row',i+1,'reference',a,'rebuilt',b))
  raise ValueError((fname,len(reference),len(result)))
print('All 34 table panels agree, including headings and page locators.')
