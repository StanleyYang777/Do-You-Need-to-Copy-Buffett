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
    for m,answers in [('Base',set()),('Free',{'BM','HML_L'})]:
        group=[r for r in hist if r['first']=='1970' and r['model']==m and r['code'] in codes]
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
        q=next(r for r in rows('data/rolling_counts') if r['code']==name and r['start']=='2014-04' and r['model']=='One')
        check((int(q['n']),int(q['match']),int(q['both']))==(22,m,b),'Ten-year counts')
    check(len(rows('tables/map'))==25,'Table count')
    print('April 2014 through December 2025   90/10 12.47%, Berkshire 12.59%.')
    print('Summary checks passed. For a monthly reconstruction, follow DATA.md.')
if __name__=='__main__':
    main()
