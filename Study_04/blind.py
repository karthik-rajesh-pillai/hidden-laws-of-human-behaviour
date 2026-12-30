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
r=read('resp','TUCASEID TUYEAR TUDIARYDAY TUFNWGTP TELFS TRHOLIDAY TRNUMHOU TROHHCHILD TURETOT TUFWK TUABSOT TULAY','026dcbf38665c749baa486e080273f67246135c4ee013bd364c43d757adeda9d')
r=r[r.TUYEAR<=2019].set_index(K)
a=read('act','TUCASEID TUACTIVITY_N TUACTDUR24 TRTIER1P TEWHERE','8d2540316e04f7840f27cbe71f49fcab24688d8aeeec42ddad1c3b3ea052a2db')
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
b=a.groupby(block).agg({K:'first','c':'first','d':'sum','end':'last','TEWHERE':'last'}).reset_index(drop=True)
del a,block
b['pos']=b.groupby(K).cumcount()
b['place']=b.TEWHERE.where(b.TEWHERE.isin([*range(1,22),30,31,32]),0).astype(int)
b['before']=b.groupby(K).place.shift()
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
rows['clock']=((rows.end+240)%1440//60)
rows['duration']=np.searchsorted([5,15,30,60,120],rows.d)
tr=(rows.yr<=2012).to_numpy()
y=rows.y.to_numpy(int);w=rows.TUFNWGTP.to_numpy()
key=np.zeros(len(rows),int);width=1;parent=np.ones(17)/17
for col,size in [(None,1),('clock',24),('c',17),('duration',6)]:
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
del b
prev=v.p.to_numpy(int);yt=v.y.to_numpy(int);cur=v.c.to_numpy(int)
assert np.all(freq[np.arange(n),prev]>0) and np.all(prev!=cur) and np.all(cur!=yt)
assert np.all(freq.sum(1)<=positions) and np.all(mins.sum(1)<=v.end-v.d)
nt=len(idx);fit=slice(0,nt)
wt=v.TUFNWGTP.to_numpy()
def features(s,level,order):
    z=v.iloc[s];j=np.tile(np.arange(17),len(z))
    cols=[j,np.repeat(cur[s],17),np.zeros(len(j),int),parent[z.key].ravel()]
    for x in [(z.end+240)%1440,z.d,z.pos]:cols.append(np.repeat(x.to_numpy(),17))
    cols.extend([freq[s].ravel(),mins[s].ravel(),np.repeat((freq[s]>0).sum(1),17)])
    cats=[0,1,2]
    if order:
        lag=np.repeat(prev[s],17);cats.append(len(cols));cols.extend([lag,lag==j])
    for var in ['place','before'][:level]:
        cats.append(len(cols));cols.append(np.repeat(z[var].to_numpy(),17))
    keep=(j!=cols[1])
    return np.column_stack(cols).astype('float32')[keep],keep,cats
pred={}
for level in [2]:
    for order in [True]:
        X,mask,cats=features(fit,level,order)
        label=(np.arange(17)==yt[fit,None]).ravel()[mask]
        assert label.sum()==nt and np.isfinite(X).all()
        model=HistGradientBoostingClassifier(categorical_features=cats,max_iter=80,max_leaf_nodes=23,
            learning_rate=.12,min_samples_leaf=90,l2_regularization=2,early_stopping=False,random_state=19)
        print('Training',level,order,X.shape,flush=True)
        model.fit(X,label,sample_weight=np.repeat(wt[fit]/wt[fit].mean(),16))
        del X
        probs=[]
        for i in range(nt,n,20000):
            X,keep,_=features(slice(i,min(i+20000,n)),level,order)
            pr=np.zeros(len(keep));pr[keep]=model.predict_proba(X)[:,1]
            pr=pr.reshape(-1,17);probs.append(pr/pr.sum(1,keepdims=True))
        pred[level,order]=np.vstack(probs)
        print('Done',level,order,flush=True)
v=v.iloc[nt:];t=yt[nt:];p=prev[nt:];w=wt[nt:];c=cur[nt:];i=np.arange(len(v))
assert v.yr.min()==2016 and v.yr.max()==2019
assert all(np.allclose(x.sum(axis=1),1) for x in pred.values())
def loss(x):return -np.log2(x[i,t])
def mean(x):return np.average(x,weights=w)
full=pred[2,True]
err=loss(full);hit=(full.argmax(1)==t).astype(float)

E=v.TELFS.isin([1,2]).to_numpy()
R=((v.TELFS==5)&((v.TURETOT==1)|(v.TUFWK==3)|(v.TUABSOT==3)|(v.TULAY==3))).to_numpy()
H=v.TRHOLIDAY.to_numpy()==1;S=v.TUDIARYDAY.isin([1,7]).to_numpy()
U=v.TELFS.isin([3,4]).to_numpy()
res=[]
for name,g in [('employed',E),('retired',R),('unemployed',U),('all',i>=0)]:
    for day,sel in [('weekday',~S),('weekend',S)]:
        ii=g&~H&sel
        res.append([name,day,ii.sum(),np.average(err[ii],weights=w[ii]),np.average(hit[ii],weights=w[ii])])
d=pd.DataFrame(res,columns='group day events bits accuracy'.split());d.to_csv('blind.csv',index=False);print(d)
ctx=pd.DataFrame(dict(id=v[K].to_numpy(),w=w,err=err,hit=hit,cur=c,
 hour=(v.end.to_numpy()+240)%1440//60,setting=v.place.to_numpy(),duration=v.duration.to_numpy(),
 year=v.yr.to_numpy(),prior=p,side=S.astype(int)))
exec(compile(open('overlap.py').read().replace("overlap.csv","blind_overlap.csv"),'overlap.py','exec'))
