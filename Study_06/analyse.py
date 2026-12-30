from pathlib import Path
from urllib.request import urlretrieve
import hashlib
import numpy as np
import pandas as pd
from scipy.stats import t
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
threadpool_limits(1)
file=Path('esm.csv')
if not file.exists():urlretrieve('https://osf.io/download/gnxw7/',file)
assert hashlib.sha256(file.read_bytes()).hexdigest()=='de223ef8ef6be6f9b411e9ba9ea72009f81d3d2e887c3e9763a2a3cc7590891f'
d=pd.read_csv(file).sort_values(['id','day0','beep']).reset_index(drop=True)
assert not d.duplicated(['id','day0','beep']).any()
tasks=['DS02_0'+str(j) for j in range(1,8)]
for col in tasks:d[col]=d[col].map({True:1.,False:0.})
d['ok']=d.FINISHED & d.toolate.eq(0)&d.DS01.isin([1,2])
d['study']=d.DS01.eq(1).astype(int)
d['week']=(d.day0>=7).astype(int)
d['interest']=d.SM04_07.where(d.SM04_07.between(1,7))
d['obligation']=d.SM04_02.where(d.SM04_02.between(1,7))
d['enjoyment']=d.SM04_08.where(d.SM04_08.between(1,7))
d['importance']=d.SM04_05.where(d.SM04_05.between(1,7))
d['dayid']=d.groupby(['id','day0']).ngroup()
d['dow']=pd.to_datetime(d.STARTED).dt.dayofweek
d['mask6']=d[tasks[:6]].fillna(0).astype(int).values @ (2**np.arange(6))
d['usable']=d.ok & d.study.eq(1)&d[tasks].notna().all(axis=1)
p=d.groupby('dayid').shift(1)
d['prev']=p.study.where(p.ok.eq(True)&p.beep.eq(d.beep-1))
d["pm"]=p.mask6.where(d.prev.eq(1)&p.usable.eq(True)).fillna(0).astype(int)
pool={k:list(g.itertuples()) for k,g in d[d.usable].groupby(['id','beep'])}
rows=[]
cols=["dayid","id","day0","beep","IV01_01","usable","mask6","study","ok","week","dow","prev"]
for _,g in d[cols].groupby('dayid'):
    seq=list(g.itertuples())
    for i,a in enumerate(seq):
        if not a.usable or not a.mask6:continue
        for n in (1,2):
            s=seq[i:i+n+1];b=s[-1]
            if b.beep!=a.beep+n or len(s)!=n+1 or not b.usable or not all(x.ok and x.IV01_01<z.IV01_01 for x,z in zip(s,s[1:])):continue
            typ='SS' if n==1 else ('SSS' if s[1].study else 'SNS')
            donors=[x for x in pool[b.id,b.beep] if x.day0!=b.day0]
            def score(x,m=63,j=False):
                v=a.mask6&x.mask6&m
                return v.bit_count()/(a.mask6|x.mask6).bit_count() if j else float(bool(v))
            r=dict(blockid=a.week,mid=s[1].mask6,id=a.id,kind=typ,slot=b.beep,day=a.day0,first=a.mask6,last=b.mask6,hours=(b.IV01_01-a.IV01_01)/3600,obs=score(b),nd=len(donors))
            for k,ds in dict(exact=[x for x in donors if x.pm==s[1].mask6 and x.pm] if typ=="SSS" else [],middle=[x for x in donors if x.prev==0] if typ=="SNS" else [x for x in donors if x.pm and not (x.pm&a.mask6)],main=donors,block=[x for x in donors if x.week==b.week],weekday=[x for x in donors if x.dow==b.dow],previous=[x for x in donors if x.prev==b.prev],count=[x for x in donors if x.mask6.bit_count()==b.mask6.bit_count()],single=donors if a.mask6.bit_count()==1 else [],noLecture=donors if a.mask6&62 else [],jaccard=donors,known=donors if a.beep==1 or pd.notna(a.prev) else []).items():
                if ds:
                    sc=lambda x:score(x,62 if k=='noLecture' else 63,k=='jaccard')
                    r[k]=sc(b)-np.mean([sc(x) for x in ds]);r[k+'obs']=sc(b)
            rows.append(r)
f=pd.DataFrame(rows)
ids=f.id.unique()
rng=np.random.default_rng(61228)
W=rng.multinomial(len(ids),np.ones(len(ids))/len(ids),5000).astype(float)
out=[];boot={}
def estimate(g,k,name):
    g=g.dropna(subset=[k])
    u=g.groupby('id')[k].agg(['sum','size']).reindex(ids,fill_value=0)
    if name=='equal':
        u['sum']=u['sum']/u['size'].clip(lower=1);u['size']=u['size'].clip(upper=1)
    est=u['sum'].sum()/u['size'].sum()
    v=(W@u['sum'])/np.maximum(W@u['size'],1)
    boot[name,kind]=(est,v)
    obs=g.groupby('id')[k+'obs'].mean().mean() if name=='equal' else g[k+'obs'].mean()
    out.append([name,kind,len(g),g.id.nunique(),obs,obs-est,est,*np.quantile(v,[.025,.975]),g.hours.median()])
shared=set(f.query("kind=='SNS'").dropna(subset=['main']).id)&set(f.query("kind=='SSS'").dropna(subset=['main']).id)
for kind,g in f.groupby('kind'):
    print(kind,len(g),g.obs.sum(),g.id.nunique(),g.loc[g.main.notna(),'obs'].sum())
    for key in 'main block weekday previous count single noLecture jaccard known'.split():estimate(g,key,key)
    estimate(g,'main','equal')
    estimate(g[g.id.isin(shared)],'main','shared')
for name in ['main','shared','previous','equal']:
    a,b=boot[name,'SSS'];x,z=boot[name,'SNS']
    print(name,a-x,np.quantile(b-z,[.025,.975]))
    out.append([name,'SSS-SNS',None,None,None,None,a-x,*np.quantile(b-z,[.025,.975]),None])
pd.DataFrame(out,columns='test kind events students observed reference delta low high hours'.split()).to_csv('effects.csv',index=False)
# Post hoc decomposition and paired contrasts
for kind,g in f.groupby('kind'):
    for j in [0,1]:estimate(g[g.blockid==j],'main','wave'+str(j+1))
g=f.query("kind=='SSS' and mid>0")
same=(g.mid & g['first'])>0
estimate(g[same],'main','retained')
estimate(g[~same],'main','switched')
for name in ['retained','switched']:
    a,b=boot[name,'SSS'];x,z=boot['main','SNS']
    out.append([name,'SSS-SNS',None,None,None,None,a-x,*np.quantile(b-z,[.025,.975]),None])
# Match each break to available switch events with identical starting flags
for cols in [['id','first'],['id','first','slot'],['id','first','blockid']]:
    ref=g[~same].groupby(cols).obs.mean().rename('other')
    h=f.query("kind=='SNS'").join(ref,on=cols).dropna(subset=['other']).copy()
    h['paired']=h.obs-h.other;h['pairedobs']=h.obs
    kind='SNS';estimate(h,'paired','vsSwitch_'+('_'.join(cols)))
pd.DataFrame(out,columns='test kind events students observed reference delta low high hours'.split()).to_csv('effects.csv',index=False)
for key in ['middle','block','noLecture','single','count','jaccard']:
    for kind,h in [('SNS',f.query("kind=='SNS'")),('switch',g[~same])]:
        estimate(h,key,'check_'+key)
    a,b=boot['check_'+key,'SNS'];x,z=boot['check_'+key,'switch']
    out.append(['check_'+key,'SNS-switch',None,None,None,None,a-x,*np.quantile(b-z,[.025,.975]),None])
pd.DataFrame(out,columns='test kind events students observed reference delta low high hours'.split()).to_csv('effects.csv',index=False)
for kind,h in [('SNS',f.query("kind=='SNS'")),('switch',g[~same])]:
    matched=h.dropna(subset=['middle']).copy()
    estimate(matched,'main','fixed')
    if kind=='switch':estimate(h,'exact','exact')
a,b=boot['fixed','SNS'];x,z=boot['fixed','switch']
out.append(['fixed','SNS-switch',None,None,None,None,a-x,*np.quantile(b-z,[.025,.975]),None])
pd.DataFrame(out,columns='test kind events students observed reference delta low high hours'.split()).to_csv('effects.csv',index=False)
