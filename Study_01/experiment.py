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
out=[]; effects=[]; matrix=[]; parts=[]
def run(collapse):
    tag='merged' if collapse else 'original'
    if collapse:
        block=((a[K]!=a[K].shift())|(a.c!=a.c.shift())).cumsum()
        b=a.groupby(block).agg({K:'first','c':'first','d':'sum','end':'last'})
    else:b=a.copy()
    b['p']=b.groupby(K).c.shift()
    b['y']=b.groupby(K).c.shift(-1)
    b=b[(b.p<17)&(b.c<17)&(b.y<17)].join(r,on=K)
    b['clock']=((b.end+240)%1440//60)+24*b.TUDIARYDAY.isin([1,7])
    b['duration']=np.searchsorted([5,15,30,60,120],b.d)
    tr=(b.TUYEAR<=2015).to_numpy()
    te=~tr
    v=b[te]
    assert not set(v.index.intersection(b[tr].index)) and not set(v[K]).intersection(b.loc[tr,K])
    print(tag,'train/validation',tr.sum(),te.sum(),b.loc[tr,K].nunique(),v[K].nunique(),flush=True)
    y=b.y.to_numpy(dtype=int); n=17; weights=b.TUFNWGTP.to_numpy()
    weights=weights/weights[tr].mean()
    # Hierarchical categorical frequency tables with 50 pseudo-observations.
    parent=np.ones(n)/n
    key=np.zeros(len(y),dtype=np.int64); width=1
    losses={}; hits={}
    for name,col,size in [('base',None,1),('clock','clock',48),('current','c',17),('duration','duration',6),('history','p',17)]:
        if col:
            key=key*size+b[col].to_numpy(dtype=int);width*=size
        counts=np.bincount(key[tr]*n+y[tr],weights=weights[tr],minlength=width*n).reshape(-1,n)
        prior=parent if col is None else np.repeat(parent,size,axis=0)
        parent=(counts+50*prior)/(counts.sum(axis=1,keepdims=True)+50)
        assert np.allclose(parent.sum(axis=1),1)
        pred=parent[key[te]]
        losses[name]=-np.log2(pred[np.arange(len(v)),y[te]])
        hits[name]=pred.argmax(axis=1)==y[te]
        if name=='duration':
            base_pred=pred
        if name=='history':
            # Exploratory decomposition added after inspecting the first validation run.
            # Keep baseline odds among non-returns, substitute history's probability of returning.
            prev=v.p.to_numpy(int)
            idx=np.arange(len(v))
            p0=base_pred[idx,prev]; p1=pred[idx,prev]
            hybrid=base_pred*((1-p1)/(1-p0))[:,None]
            hybrid[idx,prev]=p1
            assert np.allclose(hybrid.sum(axis=1),1)
            losses['return_only']=-np.log2(hybrid[idx,y[te]])
            hits['return_only']=hybrid.argmax(axis=1)==y[te]
            binary=losses['duration']-losses['return_only']
            residual=losses['return_only']-losses['history']
            assert np.allclose(residual[prev==y[te]],0)
            for yr in [0,2016,2017,2018,2019]:
                take=np.ones(len(v),bool) if yr==0 else (v.TUYEAR==yr).to_numpy()
                w=weights[te][take]
                x1,x2=[np.average(x[take],weights=w) for x in (binary,residual)]
                parts.append([tag,yr or 'all',x1,x2,x1/(x1+x2)])

            # Negative control: shuffle previous labels within identical baseline states.
            rng=np.random.default_rng(78)
            state=key[te]//17
            ix=np.lexsort((rng.random(len(v)),state))
            jx=np.lexsort((rng.random(len(v)),state))
            perm=key[te].copy();perm[ix]=key[te][jx]
            assert (perm//17==state).all()
            null=-np.log2(parent[perm,y[te]])
    for name in losses:
        for weighted,w in [('weighted',weights[te]),('unweighted',np.ones(len(v)))]:
            out.append([tag,weighted,name,np.average(losses[name],weights=w),np.average(hits[name],weights=w)])
    delta=losses['duration']-losses['history']
    # Resample diaries as clusters. Descriptive bootstrap, not a survey-design CI.
    def report(name,mask):
        f=pd.DataFrame({'id':v[K].to_numpy(),'weight':weights[te],'gain':weights[te]*delta})[mask]
        g=f.groupby('id')[['weight','gain']].sum().to_numpy()
        rng=np.random.default_rng(2026)
        bs=[]
        for _ in range(20):
            z=g[rng.integers(0,len(g),(50,len(g)))].sum(axis=1)
            bs.extend(z[:,1]/z[:,0])
        effects.append([tag,name,len(f),len(g),g[:,1].sum()/g[:,0].sum(),*np.quantile(bs,[.025,.975]),delta[mask].mean()])
    report('all',np.ones(len(v),bool))
    report('no travel in triple',((v.p!=16)&(v.c!=16)&(v.y!=16)).to_numpy())
    report('current is travel',(v.c==16).to_numpy())
    report('current not travel',(v.c!=16).to_numpy())
    for year in range(2016,2020):report(str(year),(v.TUYEAR==year).to_numpy())
    for name,mask in [('return',v.p==v.y),('other',v.p!=v.y)]:
        matrix.append([tag,name,np.average(mask,weights=weights[te]),np.average(delta[mask],weights=weights[te][mask]),np.average(delta*mask,weights=weights[te])])
    print('shuffled gain',np.average(losses['duration']-null,weights=weights[te]),flush=True)
    out.append([tag,'weighted','shuffled',np.average(null,weights=weights[te]),np.nan])
for variant in (False,True):run(variant)
for name,cols,data in [('parts','coding year return_decision other_choice return_fraction',parts),('models','coding weights model bits accuracy',out),('effects','coding group events diaries gain low high unweighted',effects),('returns','coding type share mean_gain contribution',matrix)]:
    frame=pd.DataFrame(data,columns=cols.split())
    frame.to_csv(name+'.csv',index=False);print(frame.round(5).to_string(index=False))
