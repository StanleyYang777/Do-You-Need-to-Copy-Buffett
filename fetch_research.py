"""Request original research files from their publishers for local use."""
import csv
import shutil
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
raw = ROOT/'raw'
raw.mkdir(exist_ok=True)
with (ROOT/'inputs/strategies.csv').open(encoding='utf-8-sig') as f:
    links = {u.rsplit('/',1)[-1]:u for row in csv.DictReader(f) for u in row['source_files'].split()}
links['Goyal.xlsx']='https://docs.google.com/spreadsheets/d/17mw_IpaiLFDrGnrPRQ2o1ugV5nJsZuD1/export?format=xlsx'
allowed = {'global-q.org','mba.tuck.dartmouth.edu','www.aqr.com','docs.google.com'}
for name,link in sorted(links.items()):
    if urllib.parse.urlparse(link).hostname not in allowed or not link.startswith('https://') or Path(name).name!=name:
        raise ValueError('Unexpected publisher URL')
    path = raw/name
    if path.is_file() and zipfile.is_zipfile(path):
        continue
    if name=='prof_monthly_2025.zip' and (raw/'GPA.csv').is_file():
        continue
    tmp = path.with_suffix('.part')
    try:
        with urllib.request.urlopen(link,timeout=60) as r, tmp.open('wb') as f:
            shutil.copyfileobj(r,f)
        if not zipfile.is_zipfile(tmp):
            raise ValueError('Expected a ZIP or XLSX')
        tmp.replace(path)
        print('Saved',name)
    except Exception as exc:
        print('Obtain manually from the publisher',name,link,type(exc).__name__)
    finally:
        tmp.unlink(missing_ok=True)
