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
del b
prev=v.p.to_numpy(int);yt=v.y.to_numpy(int);cur=v.c.to_numpy(int)
assert np.all(freq[np.arange(n),prev]>0) and np.all(prev!=cur) and np.all(cur!=yt)
assert np.all(freq.sum(1)<=positions) and np.all(mins.sum(1)<=v.end-v.d)
nt=len(idx);fit=slice(0,nt)
wt=v.TUFNWGTP.to_numpy()
def features(s,level,order):
    z=v.iloc[s];j=np.tile(np.arange(17),len(z))
    cols=[j,np.repeat(cur[s],17),np.repeat(z.TUDIARYDAY.to_numpy(),17),parent[z.key].ravel()]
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
for level in range(3):
    for order in [False, True]:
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
scores=[]; gains=[]; ret=[]
for level in range(3):
    B,C=pred[level,False],pred[level,True]
    for order,x in [(False,B),(True,C)]:
        scores.append([level,order,mean(loss(x)),mean(x.argmax(1)==t),loss(x).mean()])
    gains.append(loss(B)-loss(C))
    hybrid=B*((1-C[i,p])/(1-B[i,p]))[:,None];hybrid[i,p]=C[i,p]
    assert np.allclose(hybrid.sum(1),1)
    ret.append(loss(B)-loss(hybrid))
stats=pd.DataFrame(scores,columns='places order bits accuracy unweighted'.split())
stats.to_csv('models.csv',index=False)
print(stats.to_string(index=False),flush=True)
# All masks are known at the forecast boundary.
a=v.before.to_numpy(int);b=v.place.to_numpy(int)
known=(a>0)&(b>0)
fixed=known&((a<=11)|(a>=30))&((b<=11)|(b>=30))&(p!=16)&(c!=16)
groups={'all':i>=0,'current travel':c==16,'previous travel':p==16,
'neither travel':(p!=16)&(c!=16),'known settings':known,'missing setting':~known,
'both home':fixed&(a==1)&(b==1),'same type':fixed&(a==b),'different types':fixed&(a!=b)}
for year in range(2016,2020):groups[str(year)]=v.yr.to_numpy()==year
report=[]
for group,g in groups.items():
    delta=np.column_stack([*gains,gains[0]-gains[2],ret[2],loss(pred[0,True])-loss(pred[2,True])])
    tmp=pd.DataFrame(np.column_stack([w[g],delta[g]*w[g,None]]))
    z=tmp.groupby(v[K].to_numpy()[g]).sum().to_numpy()
    est=z.sum(0)[1:]/z[:,0].sum()
    rng=np.random.default_rng(125);bs=[]
    for _ in range(40):
        q=z[rng.integers(0,len(z),(25,len(z)))].sum(1)
        bs.append(q[:,1:]/q[:,0,None])
    draws=np.vstack(bs)
    lo,hi=np.quantile(draws,[.025,.975],axis=0)
    for j,contrast in enumerate(['order0','order1','order2','attenuation','return2','location_after_order']):
        report.append([group,contrast,len(tmp),len(z),est[j],lo[j],hi[j],(z[:,j+1]/z[:,0]).mean()])
    for j,k,name in [(3,0,'attenuation_share'),(4,2,'return_share')]:
        low,high=np.quantile(draws[:,j]/draws[:,k],[.025,.975])
        report.append([group,name,len(tmp),len(z),est[j]/est[k],low,high,np.nan])
rpt=pd.DataFrame(report,columns='group contrast events diaries estimate low high equal_diary'.split())
rpt.to_csv('contrasts.csv',index=False)
print(rpt.query('group=="all" or contrast=="order2"').round(6).to_string(index=False))
