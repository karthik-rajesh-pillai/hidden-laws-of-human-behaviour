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
for level in [2]:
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
base,full=pred[2,False],pred[2,True]
err=loss(full); improvement=loss(base)-err; hit=(full.argmax(axis=1)==t).astype(float)
ref=pd.read_csv('reference.csv')
for order,x in [(False,base),(True,full)]:
    row=ref[(ref.places==2)&(ref.order==order)].iloc[0]
    np.testing.assert_allclose([mean(loss(x)),mean(x.argmax(1)==t)],[row.bits,row.accuracy],atol=1e-7)
print('Study 03 scores reproduced.',flush=True)
E=v.TELFS.isin([1,2]).to_numpy()
U=v.TELFS.isin([3,4]).to_numpy()
R=((v.TELFS==5)&((v.TURETOT==1)|(v.TUFWK==3)|(v.TUABSOT==3)|(v.TULAY==3))).to_numpy()
H=v.TRHOLIDAY.to_numpy()==1
S=v.TUDIARYDAY.isin([1,7]).to_numpy()
A=v.TRNUMHOU.to_numpy()==1
F=v.TROHHCHILD.to_numpy()==1
assert not (A&F).any() and not (E&R).any()
g={'all':i>=0,'employed':E,'unemployed':U,'retired':R,'alone':A,'own child':F,
   'regular':~H,'holiday':H,'weekend':S&~H,'weekday':~S&~H}
for label,sub in [('E',E),('U',U),('R',R),('alone',A),('child',F)]:
    g[label+' weekday']=sub&~S&~H
    g[label+' weekend']=sub&S&~H
for year in range(2016,2020):
    for lab,sub in [('weekday',~S),('weekend',S)]:
        g[str(year)+' '+lab]=E&sub&~H&(v.yr.to_numpy()==year)
diary=pd.DataFrame(dict(id=v[K].to_numpy(),w=w,loss=w*err,acc=w*hit,order_gain=w*improvement,
    events=np.ones(len(w)))).groupby('id').sum()
rng=np.random.default_rng(44);est={};boot={};groups=[]
for name,mask in g.items():
    z=diary.loc[np.unique(v[K].to_numpy()[mask])].to_numpy()
    W,L,P,G,N=z.sum(axis=0)
    assert N==mask.sum()
    est[name]=np.array([L/W,P/W,G/W,np.average(z[:,1]/z[:,0],weights=z[:,0]/z[:,4])])
    groups.append([name,len(z),int(N),*est[name]])
    rep=[]
    for _ in range(40):
        sub=z[rng.integers(0,len(z),(25,len(z)))]
        q=sub.sum(axis=1)
        rep.append(np.column_stack([q[:,1:4]/q[:,0,None],(sub[:,:,1]/sub[:,:,4]).sum(1)/(sub[:,:,0]/sub[:,:,4]).sum(1)]))
    boot[name]=np.vstack(rep)
metrics=['bits','accuracy','order_gain','diary_bits']
tab=pd.DataFrame(groups,columns=['group','diaries','events']+metrics)
tab.to_csv('groups.csv',index=False);print(tab.round(5).to_string(index=False),flush=True)
comparisons=[]
def compare(name,terms):
    point=sum(est[k]*sign for k,sign in terms.items())
    draws=sum(boot[k]*sign for k,sign in terms.items())
    lo,hi=np.quantile(draws,[.025,.975],axis=0)
    for j,m in enumerate(metrics):comparisons.append([name,m,point[j],lo[j],hi[j]])
for x in ['E','U','R','alone','child',*map(str,range(2016,2020))]:
    compare(x+' weekend gap',{x+' weekend':1,x+' weekday':-1})
compare('E minus R weekend gap',{'E weekend':1,'E weekday':-1,'R weekend':-1,'R weekday':1})
for a1,b1 in [('weekend','weekday'),('holiday','regular'),('unemployed','employed'),('retired','employed'),('own child','alone')]:
    compare(a1+' minus '+b1,{a1:1,b1:-1})
o=pd.DataFrame(comparisons,columns='contrast metric estimate low high'.split());o.to_csv('comparisons.csv',index=False)
print(o[o.metric=='bits'].round(5).to_string(index=False),flush=True)
# Pair aggregate contexts on either side, recomputing overlap when the specification changes.
ctx=pd.DataFrame(dict(id=v[K].to_numpy(),w=w,err=err,hit=hit,cur=c,
 hour=(v.end.to_numpy()+240)%1440//60,setting=v.place.to_numpy(),duration=v.duration.to_numpy(),
 year=v.yr.to_numpy(),prior=p,side=S.astype(int)))
exec(compile(open('overlap.py').read(),'overlap.py','exec'))
