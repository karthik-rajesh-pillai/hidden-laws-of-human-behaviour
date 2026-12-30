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
del b
prev=v.p.to_numpy(int);yt=v.y.to_numpy(int);cur=v.c.to_numpy(int)
assert np.all(freq[np.arange(n),prev]>0) and np.all(prev!=cur) and np.all(cur!=yt)
assert np.all(freq.sum(1)<=positions) and np.all(mins.sum(1)<=v.end-v.d)
def features(s,mode):
    z=v.iloc[s];j=np.tile(np.arange(17),len(z))
    cols=[j,np.repeat(cur[s],17),np.repeat(z.TUDIARYDAY.to_numpy(),17),parent[z.key].ravel()]
    for x in [(z.end+240)%1440,z.d,z.pos]:cols.append(np.repeat(x.to_numpy(),17))
    if mode>=1:
        cols.extend([freq[s].ravel(),mins[s].ravel(),np.repeat((freq[s]>0).sum(1),17)])
    if mode>=2:
        lag=np.repeat(prev[s],17);cols.extend([lag,lag==j])
    keep=(j!=cols[1])
    return np.column_stack(cols).astype('float32')[keep],keep
nt=len(idx);fit=slice(0,nt)
wt=v.TUFNWGTP.to_numpy()
pred=[]
for mode in range(3):
    X,mask=features(fit,mode)
    label=(np.arange(17)==yt[fit,None]).ravel()[mask]
    assert label.sum()==nt
    model=HistGradientBoostingClassifier(categorical_features=[0,1,2]+([10] if mode==2 else []),
        max_iter=80,max_leaf_nodes=23,learning_rate=.12,min_samples_leaf=90,l2_regularization=2,
        early_stopping=False,random_state=19)
    print('Training',mode,X.shape,flush=True)
    model.fit(X,label,sample_weight=np.repeat(wt[fit]/wt[fit].mean(),16))
    del X
    probs=[]
    for i in range(nt,n,20000):
        X,keep=features(slice(i,min(i+20000,n)),mode)
        pr=np.zeros(len(keep));pr[keep]=model.predict_proba(X)[:,1]
        pr=pr.reshape(-1,17);probs.append(pr/pr.sum(1,keepdims=True))
    pred.append(np.vstack(probs))
    print('Done',mode,flush=True)
v=v.iloc[nt:];t=yt[nt:];p=prev[nt:];w=wt[nt:];c=cur[nt:];i=np.arange(len(v))
assert v.yr.min()==2016 and v.yr.max()==2019
assert all(np.allclose(x.sum(1),1) for x in pred)
A,B,C=pred
def loss(x):return -np.log2(x[i,t])
def mean(x):return np.average(x,weights=w)
summary=[]
for name,x in zip(['context','frequency','history'],pred):
    summary.append([name,mean(loss(x)),mean(x.argmax(1)==t),loss(x).mean()])
# Hybrid only swaps the return probability, preserving all alternative odds.
h=B*((1-C[i,p])/(1-B[i,p]))[:,None];h[i,p]=C[i,p]
assert np.allclose(h.sum(1),1)
gain=loss(B)-loss(C);binary=loss(B)-loss(h)
tie=(freq[nt:]==freq[nt:][i,p,None])&(np.arange(17)!=c[:,None])&(np.arange(17)!=p[:,None])
groups={'all':i>=0,'same-count alternative':tie.any(1),'later in diary':positions[nt:]>=5,
'no travel in triple':(c!=16)&(t!=16)&(p!=16),'non-travel origin':(c!=16)&(p!=16)}
for year in range(2016,2020):groups[str(year)]=v.yr.to_numpy()==year
stats=[]
for name,g in groups.items():
    f=pd.DataFrame({'id':v[K].to_numpy()[g],'w':w[g],'d':(w*gain)[g],'b':(w*binary)[g]})
    z=f.groupby('id')[['w','d','b']].sum().to_numpy()
    W,D,H=z.sum(0)
    rng=np.random.default_rng(120);bs=[]
    for _ in range(20):
        q=z[rng.integers(0,len(z),(50,len(z)))].sum(1)
        bs.append(np.c_[q[:,1]/q[:,0],q[:,2]/q[:,1]])
    ci=np.quantile(np.vstack(bs),[.025,.975],axis=0)
    stats.append([name,len(f),len(z),D/W,ci[0,0],ci[1,0],H/W,H/D,ci[0,1],ci[1,1],(z[:,1]/z[:,0]).mean()])
for path,labels,data in [('scores','model bits accuracy unweighted_bits',summary),('checks','group events diaries gain low high return_gain return_share share_low share_high equal_diary',stats)]:
    tab=pd.DataFrame(data,columns=labels.split());tab.to_csv(path+'.csv',index=False);print(tab.round(5).to_string(index=False))
