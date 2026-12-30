"""Run with Python 3 and pandas. Only aggregate outputs leave this directory."""
from pathlib import Path
from zipfile import ZipFile
from urllib.request import urlretrieve
import hashlib
import pandas as pd
def read(part,columns):
    p=Path(part+'.zip')
    if not p.exists():
        urlretrieve(f'https://www.bls.gov/tus/datafiles/atus{part}-0325.zip',p)
    print(part,hashlib.sha256(p.read_bytes()).hexdigest())
    with ZipFile(p) as z:
        name,=[n for n in z.namelist() if n.lower().endswith('.dat')]
        with z.open(name) as f:
            return pd.read_csv(f,usecols=columns.split())
k='TUCASEID'
r=read('resp','TUCASEID TUYEAR')
a=read('act','TUCASEID TUACTIVITY_N TUACTDUR24 TRTIER1P')
print('Missing fields',a.isna().sum().to_dict())
assert r[k].is_unique and not r.isna().any().any()
assert not a.duplicated([k,'TUACTIVITY_N']).any()
g=a.groupby(k).agg(episodes=('TUACTIVITY_N','size'),minutes=('TUACTDUR24','sum'))
assert set(g.index)==set(r[k])
print('Diaries',len(g),'Episodes',len(a),'Full days',g.minutes.eq(1440).sum(),'Median episodes',g.episodes.median())
print('Zero-minute rows',a.TUACTDUR24.eq(0).sum(),'Negative durations',a.TUACTDUR24.lt(0).sum())
print('Tier codes',a.TRTIER1P.value_counts().sort_index().to_dict())
y=r.join(g,on=k).groupby('TUYEAR').agg(diaries=('episodes','size'),episodes=('episodes','sum'),median_episodes=('episodes','median'))
y.to_csv('survey_years.csv')
print(y.to_string())
