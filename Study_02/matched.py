"""Exploratory development only. No post-2019 outcomes are scored."""
from zipfile import ZipFile
from pathlib import Path
from urllib.request import urlretrieve
import numpy as np, pandas as pd, hashlib
from pathlib import Path
K='TUCASEID'
def read(part,columns,digest):
    p=Path(part+'.zip')
    if not p.exists():
        urlretrieve(f'https://www.bls.gov/tus/datafiles/atus{part}-0325.zip',p)
    assert hashlib.sha256(p.read_bytes()).hexdigest()==digest,'Archive changed. Review version.'
    with ZipFile(p) as z:
        name,=[n for n in z.namelist() if n.lower().endswith('.dat')]
        with z.open(name) as f: return pd.read_csv(f,usecols=columns.split())
r=read('resp','TUCASEID TUYEAR TUDIARYDAY TUFNWGTP','026dcbf38665c749baa486e080273f67246135c4ee013bd364c43d757adeda9d')
r=r[r.TUYEAR<=2019].set_index(K)
a=read('act','TUCASEID TUACTIVITY_N TUACTDUR24 TRTIER1P','8d2540316e04f7840f27cbe71f49fcab24688d8aeeec42ddad1c3b3ea052a2db')
a=a[a[K].isin(r.index)].sort_values([K,'TUACTIVITY_N'])
assert r.index.is_unique and (r.TUFNWGTP>0).all() and not a.duplicated([K,'TUACTIVITY_N']).any()
assert a.groupby(K).TUACTDUR24.sum().eq(1440).all()
print('All diaries',len(r),len(a),flush=True)
a=a.rename(columns={'TRTIER1P':'c','TUACTDUR24':'d'})
# Compute time before excluding unclassifiable activity codes.
a['end']=a.groupby(K).d.cumsum()
assert a.c.isin([*range(1,17),18,50]).all()
a.c=a.c.replace(18,17)-1
from sklearn.ensemble import HistGradientBoostingClassifier
from threadpoolctl import threadpool_limits
threadpool_limits(4)
block=((a[K]!=a[K].shift())|(a.c!=a.c.shift())).cumsum()
b=a.groupby(block).agg({K:'first','c':'first','d':'sum','end':'last'}).reset_index(drop=True)
del a,block
b['pos']=b.groupby(K).cumcount()
b['p']=b.groupby(K).c.shift()
b['y']=b.groupby(K).c.shift(-1)
b['yr']=b[K].map(r.TUYEAR)
ok=(b.p<17)&(b.c<17)&(b.y<17)
idx=np.flatnonzero(ok&(b.yr>=2013)&(b.yr<=2015))
idx=np.sort(np.random.default_rng(87).choice(idx,100000,replace=False))
val=np.flatnonzero(ok&(b.yr>=2016))
assert len(val)==566332
take=np.r_[idx,val]
rows=b.loc[ok].join(r,on=K)
rows['clock']=((rows.end+240)%1440//60)+24*rows.TUDIARYDAY.isin([1,7])
rows['duration']=np.searchsorted([5,15,30,60,120],rows.d)
tr=(rows.yr<=2012).to_numpy()
y=rows.y.to_numpy(int);w=rows.TUFNWGTP.to_numpy()
key=np.zeros(len(rows),int);width=1;parent=np.ones(17)/17
for col,size in [(None,1),('clock',48),('c',17),('duration',6)]:
    if col:
        key=key*size+rows[col].to_numpy(int);width*=size
    counts=np.bincount(key[tr]*17+y[tr],weights=w[tr]/w[tr].mean(),minlength=width*17).reshape(-1,17)
    parent=(counts+50*(parent if not col else np.repeat(parent,size,axis=0)))/(counts.sum(axis=1,keepdims=True)+50)
v=rows.loc[take].copy()
v['key']=key[rows.index.get_indexer(take)]
print('Table, fit, validation events',tr.sum(), len(idx),len(val),flush=True)
del rows
# Prefix sums minus the current activity. Code 50 occupies time but is never a target.
n=len(v); positions=v.pos.to_numpy(int)
start=take-positions
assert (b[K].to_numpy()[start]==v[K].to_numpy()).all()
freq=np.zeros((n,17),dtype=np.int16);mins=freq.copy()
for j in range(17):
    exists=(b.c.to_numpy()==j)
    for f,values in [(freq,exists),(mins,exists*b.d.to_numpy())]:
        cum=np.r_[0,np.cumsum(values)]
        f[:,j]=cum[take]-cum[start]
older_all=b.c.to_numpy()[val-2]
prev=v.p.to_numpy(int);yt=v.y.to_numpy(int);cur=v.c.to_numpy(int)
# Order reversal on the development validation set only.
n0=len(idx); v=v.iloc[n0:]; loc=val
older=older_all
recent=prev[n0:];active=cur[n0:];target=yt[n0:]
good=(v.pos.to_numpy()>=2)&(older<17)&(older!=active)
ix=np.flatnonzero(good)
lo=np.minimum(older[ix],recent[ix]);hi=np.maximum(older[ix],recent[ix])
fc=freq[n0:];a1=fc[ix,lo];a2=fc[ix,hi]
assert (lo<hi).all() and (a1>0).all() and (a2>0).all()
q=pd.DataFrame(dict(lo=lo,hi=hi,c=active[ix],clock=v.clock.to_numpy()[ix],
                    d=v.duration.to_numpy()[ix],pos=v.pos.to_numpy()[ix],
                    count=a1,alt=a2,order=(recent[ix]==lo).astype(int),
                    more=(recent[ix]==target[ix]).astype(float),less=(older[ix]==target[ix]).astype(float),
                    id=v[K].to_numpy()[ix],yr=v.yr.to_numpy()[ix]))
q=q[q['count']==q.alt]
results=[]
def estimate(q,tag,keys):
    gr=q.groupby(keys+['order'])
    tab=gr[['more','less']].sum().join(gr.size().rename('n')).unstack('order').dropna()
    n=tab.n.to_numpy(); overlap=2*n[:,0]*n[:,1]/n.sum(1)
    avg=lambda name:np.average((tab[name].to_numpy()/n).mean(1),weights=overlap)
    M,L=avg('more'),avg('less')
    results.append([tag,len(q),int(n.sum()),len(n),M,L,M-L])
keys=['lo','hi','c','clock','count']
estimate(q,'hour',keys)
estimate(q,'hour_duration',keys+['d'])
estimate(q,'hour_duration_position',keys+['d','pos'])
estimate(q[(q.hi!=16)&(q.c!=16)],'no_travel_before_forecast',keys+['d'])
estimate(q,'hour_duration_year',keys+['d','yr'])
estimate(q[(q['count']==1)],'first_occurrences',keys+['d'])
result=pd.DataFrame(results,columns='match eligible retained strata recent older difference'.split())
result.to_csv('matched.csv',index=False);print(result.to_string(index=False))
# Follow-up after inspecting the no-travel sign reversal. Freeze the observed
# overlap weights and strata. Compute diary-clustered linearised SE within cells.
q=q.copy()
q['weight']=v.TUFNWGTP.to_numpy()[ix][q.index]
q['travel']=np.select([q.c==16,q.hi==16],['current','pair'],default='none')
def contrast(f,keys,weight):
    z=f.copy()
    z['w']=z.weight if weight else 1.
    z['x']=z.more-z.less
    z['wx']=z.w*z.x
    k=keys+['order']
    s=z.groupby(k).agg(W=('w','sum'),X=('wx','sum'),N=('w','size'))
    pair=s.unstack().dropna()
    weights=pair.W.to_numpy()
    h=2*weights.prod(1)/weights.sum(1)
    h=h/h.sum()
    s=s.join(pd.Series(h,index=pair.index,name='h'),on=keys).dropna()
    s['mu']=s.X/s.W
    z=z.join(s[['W','mu','h']],on=k).dropna()
    coeff=z.h*.5*z.w/z.W
    assert np.isclose(coeff.sum(),1)
    infl=(coeff*(z.x-z.mu)).groupby(z.id).sum()
    se=np.sqrt((infl**2).sum())
    effect=(coeff*z.x).sum()
    return [len(z),len(pair),len(infl),effect,effect-1.96*se,effect+1.96*se]
extra=[]
for period,sample in [('all',q),('2016-17',q[q.yr<2018]),('2018-19',q[q.yr>=2018])]:
    for code in ['all','none','current','pair']:
        u=sample if code=='all' else sample[sample.travel==code]
        for weight in [False,True]:
            for position in [False,True]:
                extra.append([period,code,weight,position]+contrast(u,keys+['d']+(['pos'] if position else []),weight))
data=pd.DataFrame(extra,columns='period travel weighted position events strata diaries diff low high'.split())
data.to_csv('travel.csv',index=False)
print(data.query('weighted and not position').round(5).to_string(index=False))
