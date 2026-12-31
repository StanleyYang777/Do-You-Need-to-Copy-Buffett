"""Check published arithmetic without downloads or dependencies. Python 3.10+."""
from pathlib import Path
import csv, math, statistics as stats, hashlib

ROOT=Path(__file__).resolve().parent
def rows(name):
    with (ROOT/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def check(ok, label):
    if not ok:
        raise ValueError(label)
def check_close(x,y,tol,label):
    check(abs(x-y)<tol, (label,x,y))
def main():
    for line in (ROOT/'SHA256SUMS').read_text().splitlines():
        digest, name=line.split('  ',1)
        check(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name)
    print('Reference data and table files match the snapshot manifest.')
    y=[r for r in rows('inputs/annual_returns') if 1970<=int(r['year'])<=1989]
    brk=(math.prod(1+float(r['brka_AR']) for r in y)**(1/20)-1)*100
    check_close(brk,30.39,0.005,'Early Berkshire CAGR')
    hist=rows('data/hindsight')
    factors=rows('data/main_portfolios')
    codes={row['code'] for row in factors}
    check(len(codes)==len(factors)==29,'Portfolio coverage')
    for m,answers in [('Base',set()),('Bills',set()),('Free',{'BM','HML_L'})]:
        group=[r for r in hist if r['first']=='1970' and r['last']=='1989' and r['model']==m and r['code'] in codes]
        check(len(group)==29 and {r['code'] for r in group if float(r['cagr'])>=brk}==answers,m)
    print('1970–1989   0 of 29 matched at bills + 100 bp. 2 of 29 at zero interest.')
    rules={r['strategy']:r for r in rows('inputs/strategies')}
    for row in factors:
        code=row['code']
        start=max('1989-07',rules[code]['event'])
        yy,mm=map(int,start.split('-'))
        check(start==row['start'] and int(row['n'])==(2025-yy)*12+13-mm,code)
    for early,expected in [(True,(12,0,4,3,9,0)),(False,(17,5,11,11,5,6))]:
        g=[r for r in factors if (r['start']<'2006-01')==early]
        unique={r['start']:r for r in g}
        n=lambda col,target:sum(float(r[col])>=float(r[target]) for r in g)
        counts=(len(g),n('One','brk'),n('Base','brk'),n('High','brk'),n('Base','same_SPTR'),
                sum(float(r['same_SPTR'])>=float(r['brk']) for r in unique.values()))
        check(len(unique)==6 and counts==expected,'Cohort counts')
        print('Earlier' if early else 'Later',counts[2],'of',counts[0],'matched Berkshire at L1,',counts[4],'matched the financed S&P 500.')
    pub=rows('data/publication')
    for window,n,below in [(0,28,23),(5,28,17),(10,20,8)]:
        g=[r for r in pub if int(r['years'])==window]
        check(len(g)==n and sum(float(r['premium_post'])<float(r['premium_pre']) for r in g)==below,'Publication gaps')
        print('Window',window or 'all',below,'of',n,'premiums declined.')
    trust=rows('data/trust')
    v={r['start']:r for r in trust if r['code']=='SPY90' and r['model']=='One' and r['end']=='2025-12'}
    for r in v.values():
        for field,terminal in [('brk','brk_10000'),('cagr','wealth_10000')]:
            growth=100*((float(r[terminal])/10000)**(12/int(r['n']))-1)
            check_close(growth,float(r[field]),1e-5,'Terminal wealth')
    a=v['2014-04']
    check_close(float(a['cagr']),12.47,.005,'90/10 return')
    check_close(float(a['brk']),12.59,.005,'Berkshire return')
    check(float(v['2014-03']['gap'])<float(a['gap'])<0<float(v['2014-05']['gap']),'Start-month sensitivity')
    for name,m,b in [('SPY90',3,3),('SPY',15,0)]:
        q=next(r for r in rows('data/rolling_counts') if r['code']==name and r['start']=='2014-04' and r['years']=='10' and r['model']=='One')
        check((int(q['n']),int(q['match']),int(q['both']))==(22,m,b),'Ten-year counts')
    check(len(rows('tables/map'))==31,'Table count')
    checkpoints=rows('data/annual_curves')
    check([int(d['fy']) for d in checkpoints]==list(range(1965,2026)),'All fiscal years')
    for k in ('L1','L2','L3','L4','L5'):
        check(sum(math.isfinite(float(r[k])) for r in checkpoints)==61,'Annual series')
    one=rows('data/all_decades')
    series=rows('data/matched_decades')
    check(len(series)==len({(r['code'],r['start']) for r in series})==4164,'Unique portfolio-window pairs')
    check(len({r['start'] for r in series})==319,'Distinct starts')
    check(len(one)==29 and sum(int(r['eligible_decades'])==0 for r in one)==6,'C1 rows')
    def monthnum(m):
        y,n=m.split('-')
        return 12*int(y)+int(n)
    for r in one:
        q=[z for z in series if z['code']==r['code']]
        count=max(0,int(r['n'])-119)
        check(len(q)==count==int(r['eligible_decades']),r['code'])
        if not count:continue
        check([monthnum(z['start']) for z in q]==list(range(monthnum(r['start']),monthnum('2016-01')+1)),'Start coverage')
        check(all(monthnum(z['end'])-monthnum(z['start'])==119 for z in q),'Months in window')
        above=sum(float(z['delta'])>=0 for z in q)
        both=sum(float(z['delta'])>=0 and float(z['dd_delta'])>=0 for z in q)
        wins=sum(float(z['vs_sp'])>0 for z in q)
        check((above,both,wins)==tuple(int(float(r[x])) for x in ['match','both','beat_sp']),r['code'])
    dated=[r for r in rows('data/dated_premiums') if r['years']=='0']
    check(len(dated)==29 and len(rows('data/portfolio_key'))==29,'Every strategy has a date and recipe')
    for r in dated:
        check(r['entry']==max(r['event'],'1989-07') and r['post_start']==max(r['event'],'1968-01') and r['post_end']=='2025-12','Publication windows')
        if r['code']=='PE':
            check(r['pre_n']=='0' and r['pre_premium']=='' and round(float(r['post_premium']),2)==2.41,'PE post only')
        else:
            check(r['pre_start']=='1968-01' and monthnum(r['pre_end'])+1==monthnum(r['post_start']),'Consecutive date intervals')
    winners=[v for v in factors if float(v['Base'])>=float(v['brk']) and float(v['DD'])>=float(v['BRK_DD'])]
    check(len(winners)==5 and sum(int(r['n'])<120 for r in winners)==4,'Joint matches')
    check({r['code'] for r in winners}=={'TV1_20','IV60','VR60','TV60_20','IV60_20'},'Joint match identities')
    check(sum(float(r['DD'])<float(r['BRK_DD']) for r in factors)==22,'Deeper drawdowns')
    panel=[r for r in rows('data/fixed_menus') if r['menu']=='12']
    check(len(panel)==226 and all(0<=int(r['both'])<=int(r['match'])<=12 for r in panel),'Figure 1 count limits')
    j=next(r for r in panel if r['start']=='2006-01')
    check((j['end'],j['match'],j['both'])==('2015-12','5','0'),'Figure 1 example')
    print('22 deeper drawdowns. All five joint matches use total or residual volatility. Figure 1 counts verified.')
    for code,n,c,b in [('SPY',276,141,30),('PE',319,207,55),('MOM66',274,165,0),('TV1_20',119,114,114)]:
        candidates=[r for r in rows('data/rolling_counts') if r['code']==code and r['model']=='Base' and r['years']=='10']
        r=min(candidates,key=lambda d:d['start'])
        check((int(r['n']),int(r['match']),int(r['both']))==(n,c,b),'Earliest start '+code)
    print('All 29 strategies, 305 annual points and 4,164 paired ten-year comparisons verified.')

    print('April 2014 through December 2025   90/10 12.47%, Berkshire 12.59%.')
    # Reaggregate the additional comparisons from their released rows.
    cost=rows('data/cost_sensitivity')
    assert_cases={'zero':(4,12,8),'base':(4,11,5),'double':(1,6,3),'full_commission_pre2007':(4,11,5)}
    for scenario,expected in assert_cases.items():
        q=[r for r in cost if r['scenario']==scenario]
        check(len(q)==29 and {r['code'] for r in q}==codes,scenario)
        for r in q:
            matches=float(r['cagr'])>=float(r['brk'])
            both=matches and float(r['dd'])>=float(r['brk_dd'])
            check((int(r['match']),int(r['both']))==(matches,both),scenario+' '+r['code'])
        got=tuple(sum(int(r['match']) for r in q if (r['start']<'2006-01')==early) for early in [True,False])
        check(got+(sum(int(r['both']) for r in q),)==expected,scenario)
    proxies={r['code']:r for r in cost if r['scenario']=='decile_proxy'}
    for code,cagr,both in [('TV1_20',11.92,1),('IV1_20',12.01,0)]:
        check_close(float(proxies[code]['cagr']),cagr,.005,'Decile trading '+code)
        check(int(proxies[code]['both'])==both,'Decile drawdown '+code)
    early=rows('data/early_sensitivity')
    check(len(early)==24 and all(int(r['matches'])==0 for r in early if r['rate']!='Free'),'Early financing')
    free={(r['measure'],float(r['cap'])):int(r['matches']) for r in early if r['rate']=='Free'}
    check([free[('L'+str(i),3)] for i in range(1,6)]==[2,2,4,7,0],'Early measures')
    check(free['L1',2]==free['L1',2.5]==0,'Lower L1 ceilings')
    ends=[r for r in rows('data/endpoint_sensitivity') if r['end']>='2020-12']
    check(len(ends)==6 and all(int(r['rules'])==29 and int(r['later_starts'])==6 for r in ends),'Endpoint cohort')
    for field,expected in [('index_1x',[5,5,0,5,5,5]),('index_L1',[6,6,3,6,6,6]),('matches',[20,20,16,18,16,15])]:
        check([float(r[field]) for r in ends]==expected,field)
    check([round(float(r['trust_gap_pp']),2) for r in ends]==[2.22,1.55,-1.38,-.46,-.64,-.12],'Trust endpoint')
    pairs={(int(r['years']),r['unit']):r for r in rows('data/publication_sensitivity')}
    for years,expected in [(0,-2.02),(10,1.09)]:
        q=[float(r['delta_premium']) for r in pub if int(r['years'])==years and r['code']!='BMXOP']
        check_close(stats.mean(q),expected,.005,'Excluding BMXOP')
        check_close(float(pairs[years,'omit_BMXOP']['mean_change']),stats.mean(q),1e-7,'Published mean change')
    check((int(pairs[0,'studies']['declines']),int(pairs[0,'studies']['n']))==(14,15),'Study weights')
    print('Verified cost, endpoint, leverage and publication sensitivity results.')

    print('Summary checks passed. For a monthly reconstruction, follow DATA.md.')
if __name__=='__main__':
    main()
