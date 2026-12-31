"""Build local monthly research inputs from publisher downloads. No network requests."""
import argparse
import csv
import io
import re
import zipfile
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent
MONTHS = pd.period_range('1968-01', '2025-12', freq='M').astype(str)
def french(raw, stem):
    with zipfile.ZipFile(raw / (stem + '_CSV.zip')) as z:
        b = z.read(next(x for x in z.namelist() if x.lower().endswith('.csv')))
    lines = b.decode('latin1').splitlines()
    begin = next(i for i, row in enumerate(lines) if re.match(r'^ *[0-9]{6},',row))
    end = begin
    while end < len(lines) and re.match(r'^ *[0-9]{6},',lines[end]):
        end += 1
    d = pd.read_csv(io.StringIO('\n'.join(lines[begin-1:end])),index_col=0,skipinitialspace=True)
    d.columns = [x.strip().replace(' ','') for x in d.columns]
    d.index = pd.PeriodIndex(d.index.astype(str),freq='M').astype(str)
    return d.loc[MONTHS].replace([-99.99,-999],np.nan)/100

def globalq(raw, category, sort):
    with zipfile.ZipFile(raw/(category+'_monthly_2025.zip')) as z:
        label = 'portf_'+sort+'_monthly_2025.csv'
        name = next(n for n in z.namelist() if Path(n).name.lower()==label)
        d = pd.read_csv(z.open(name))
    d['date'] = d.year.astype(str)+'-'+d.month.astype(str).str.zfill(2)
    rank = next(c for c in d if c.lower().startswith('rank_'))
    return d.pivot(index='date', columns=rank,values='ret_vw').loc[MONTHS]/100

def aqr(raw, name, sheet):
    d = pd.read_excel(raw/('Quality-Minus-Junk-'+name+'-Monthly.xlsx'),sheet_name=sheet,header=None)
    d.index = pd.to_datetime(d.iloc[:,0],format='%m/%d/%Y',errors='coerce').dt.strftime('%Y-%m')
    return d[d.index.notna()].loc[MONTHS]

def build(raw, out):
    out.mkdir(exist_ok=True,parents=True)
    returns = pd.DataFrame(index=MONTHS)
    sleeves = pd.DataFrame(index=MONTHS)
    m = french(raw,'F-F_Research_Data_Factors')
    returns['RF'] = m.RF
    returns['MKT'] = sleeves['MKT'] = m['Mkt-RF']+m.RF
    for code,file,col in [('PE','E-P','Hi30'),('BM','BE-ME','Hi30'),('SIZE','ME','Lo30'),
                          ('CF','CF-P','Hi30'),('DP','D-P','Hi30'),('BETA','BETA','Lo20'),('AG','INV','Lo30')]:
        returns[code] = french(raw,'Portfolios_Formed_on_'+file)[col]
    for code,file in [('TV60','VAR'),('IV60','RESVAR')]:
        x = french(raw,'Portfolios_Formed_on_'+file)
        returns[code] = sleeves[code] = x['Lo10']
        returns[code+'_20'] = x['Lo20']
    returns['VR60'] = (returns.TV60+returns.IV60)/2
    for group,file in [('bm','2x3'),('op','ME_OP_2x3'),('inv','ME_INV_2x3'),('mom','ME_Prior_12_2')]:
        x = french(raw,'6_Portfolios_'+file)
        for i in range(6):
            sleeves[group+str(i)] = x.iloc[:,i]
    returns['SMB_L'] = sleeves[['bm0','bm1','bm2']].mean(axis=1)
    for col,pair in [('HML_L',['bm2','bm5']),('RMW_L',['op2','op5']),('CMA_L',['inv0','inv3']),('MOM',['mom2','mom5'])]:
        returns[col] = sleeves[pair].mean(axis=1)
    returns['FF3'] = returns[['MKT','SMB_L','HML_L']].mean(axis=1)
    returns['CAR4'] = (3*returns.FF3+returns.MOM)/4
    small = sleeves[[g+str(i) for g in ['bm','op','inv'] for i in range(3)]].mean(axis=1)
    returns['FF5'] = (returns.MKT+small+returns.HML_L+returns.RMW_L+returns.CMA_L)/5
    returns['BMXOP'] = french(raw,'25_Portfolios_BEME_OP_5x5').iloc[:,-1]
    returns['MOM66'] = globalq(raw,'mom','r6_6')[10]
    if (raw/'prof_monthly_2025.zip').is_file():
        returns['GPA'] = globalq(raw,'prof','gpa')[10]
    elif (raw/'GPA.csv').is_file():
        returns['GPA'] = pd.read_csv(raw/'GPA.csv',index_col='month').GPA
    else:
        raise FileNotFoundError('Supply Global-q profitability ZIP or local GPA.csv as explained in DATA.md')
    for code,q in [('TV1','tv_1'),('IV1','ivff_1')]:
        x = globalq(raw,'fric',q)
        returns[code] = sleeves[code+'a'] = x[1]
        sleeves[code+'b'] = x[2]
        returns[code+'_20'] = (x[1]+x[2])/2
    returns['VR1'] = (returns.TV1+returns.IV1)/2
    a = aqr(raw,'Six-Portfolios-Formed-on-Size-and-Quality',0)
    rf = aqr(raw,'Factors','RF').iloc[:,1].astype(float)
    sleeves['qsmall'] = a.iloc[:,3].astype(float)+rf
    sleeves['qbig'] = a.iloc[:,6].astype(float)+rf
    returns['QUAL'] = (sleeves.qsmall+sleeves.qbig)/2
    g = pd.read_excel(raw/'Goyal.xlsx',sheet_name='Monthly')
    g.index = pd.PeriodIndex(g.yyyymm.astype(int).astype(str),freq='M').astype(str)
    returns['CRSP_SP'] = g.loc[MONTHS,'ret']
    if returns.isna().any().any() or sleeves.isna().any().any():
        raise ValueError('Missing returns. Check the edition and the date range of the source files.')
    returns.to_csv(out/'research_returns.csv',index_label='month')
    sleeves.loc['1989-07':].to_csv(out/'sleeves.csv',index_label='month')
    print('Prepared',len(returns),'monthly observations and',len(sleeves.columns),'component series.')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--raw',type=Path,default=ROOT/'raw')
    ap.add_argument('--out',type=Path,default=ROOT/'inputs')
    a=ap.parse_args()
    build(a.raw,a.out)
