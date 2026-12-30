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
from sklearn.metrics import roc_auc_score
d['valid']=d.ok & (d.study.eq(0)|d.usable)
d.loc[d.study.eq(0),'mask6']=0
cols='id day0 week dow beep valid study mask6 IV01_01 DS03'.split()
pop=d[d.valid]
pools={k:list(g.itertuples()) for k,g in pop[cols].groupby(['id','beep'])}
def flags(a):return [int(bool(a.mask6&(1<<j))) for j in range(6)]
def state(a):return flags(a)+[a.study]
def overlap(a,b):return int(bool(a.mask6&b.mask6))
def hot(x,n):return [int(x==v) for v in range(n)]
events=[];pred=[]
for person,person_data in d.groupby('id'):
    history=[]
    for day,g in person_data.groupby('day0'):
        seq=list(g[cols].itertuples())
        rates=(np.sum(history,axis=0)+np.ones(7))/(len(history)+2)
        for i,a in enumerate(seq):
            if not a.valid:continue
            for j in range(i+1,len(seq)):
                b=seq[j];m=seq[j-1];lag=j-i
                if not b.valid or b.beep!=m.beep+1 or not b.IV01_01>m.IV01_01:break
                typ='other'
                if lag==2:
                    typ='gap' if not m.study else 'same' if overlap(a,m) else 'switch' if m.mask6 else 'other'
                    x=state(m)+hot(m.beep,6)+hot(m.dow,7)+hot(m.DS03,6)+list(rates)
                    pred.append((person,a.week,x,state(a),flags(b),typ))
                if not a.mask6:continue
                donors=[z for z in pools[person,b.beep] if z.day0!=day]
                ref=lambda ds:np.mean([overlap(a,z) for z in ds]) if ds else np.nan
                events.append([person,day,a.beep,a.mask6,lag,typ,b.study,overlap(a,b),ref(donors),ref([z for z in donors if z.study]),(b.IV01_01-a.IV01_01)/3600])
        history.extend([state(z) for z in seq if z.valid])
f=pd.DataFrame(events,columns='id day slot origin lag kind study y ref conditional hours'.split())
ids=d.id.unique();rng=np.random.default_rng(614)
W=rng.multinomial(len(ids),np.ones(len(ids))/len(ids),5000).astype(float)
def boot(g):
    z=g.groupby('id').v.agg(['sum','size']).reindex(ids,fill_value=0)
    return W@z['sum']/np.maximum(1,W@z['size'])
def ci(v):return list(np.quantile(v,[.025,.975]))
full=f.query('lag==4')[['id','day']]
out=[];bs={}
for name,h,col in [('all',f,'ref'),('full',f.query('slot==1').merge(full),'ref'),('study',f.query('study==1'),'conditional')]:
    for l,g in h.dropna(subset=[col]).groupby('lag'):
        g=g.assign(v=g.y-g[col]);v=boot(g);bs[name,l]=v
        out.append([name,l,len(g),g.id.nunique(),g.hours.median(),g.y.mean(),g[col].mean(),g.v.mean(),*ci(v)])
pd.DataFrame(out,columns='sample lag n people hours observed expected excess lo hi'.split()).to_csv('lags.csv',index=False)
print('lag 1 minus 2',ci(bs['all',1]-bs['all',2]))
q=f.query("lag==2 and kind in ['gap','switch','same']").copy()
ref=q.query("kind=='switch'").groupby(['id','origin']).y.mean().rename('control')
pair=q.query("kind=='gap'").join(ref,on=['id','origin']).dropna(subset=['control'])
rows=[];bv={}
for k,g in list(q.groupby('kind'))+[('paired',pair)]:
    g=g.assign(v=g.y-g.control if k=='paired' else g.y)
    bv[k]=boot(g)
    rows.append([k,len(g),g.id.nunique(),g.study.mean(),g[g.study==1].y.mean(),g.y.mean(),g.v.mean(),*ci(bv[k])])
print('gap minus switch',ci(bv['gap']-bv['switch']))
pd.DataFrame(rows,columns='kind n people study conditional overall estimate lo hi'.split()).to_csv('middle.csv',index=False)
pid,w,x,prev,y,kind=map(np.array,zip(*pred))
tr=w==0;te=w==1
print('training, scoring',tr.sum(),te.sum(),len(set(pid[te])))
def fit(X):
    return np.column_stack([LogisticRegression(max_iter=1500).fit(X[tr],a[tr]).predict_proba(X[te])[:,1] for a in y.T])
a=fit(x);b=fit(np.c_[x,prev]);Y=y[te]
def loss(p):return -np.log(np.where(Y,p,1-p))
res=[];threshold=[]
for name,mask in [('all',np.ones_like(Y,bool)),('absent',x[te,:6]==0),('gap',np.broadcast_to((kind[te]=='gap')[:,None],Y.shape)),('present',x[te,:6]==1)]:
    yy=Y[mask];pp=b[mask];base=a[mask]
    people=np.broadcast_to(pid[te,None],Y.shape)[mask]
    gain=(loss(a)-loss(b))[mask]
    res.append([name,len(yy),len(set(people)),yy.mean(),loss(a)[mask].mean(),loss(b)[mask].mean(),gain.mean(),*ci(boot(pd.DataFrame(dict(id=people,v=gain)))),roc_auc_score(yy,base),roc_auc_score(yy,pp)])
    for t in [.25,.5]:
        predpos=pp>=t
        threshold.append([name,t,predpos.sum(),int(yy[predpos].sum()),yy[predpos].mean() if predpos.any() else np.nan,yy[predpos].sum()/yy.sum()])
pd.DataFrame(res,columns='group labels people rate baseline extended gain lo hi auc0 auc1'.split()).to_csv('forecast.csv',index=False)
pd.DataFrame(threshold,columns='group cutoff alerts hits precision recall'.split()).to_csv('thresholds.csv',index=False)
# Post hoc attribution on common support, and missed-category histories
idx={(z.id,z.day0,z.beep):z for z in pop[cols].itertuples()}
extra=[]
for r in f.itertuples():
    ds=[z for z in pools[r.id,r.slot+r.lag] if z.day0!=r.day]
    def absent(day):
        for t in range(r.slot+1,r.slot+r.lag):
            v=idx.get((r.id,day,t))
            if v is None or v.mask6&r.origin:return False
        return True
    if np.isfinite(r.conditional):
        extra.append([r.id,r.lag,'category',r.y-r.study*r.conditional])
        extra.append([r.id,r.lag,'study',r.study*r.conditional-r.ref])
    if r.lag>=2 and absent(r.day):
        for k,ds2 in [('absent',ds),('aligned',[z for z in ds if absent(z.day0)])]:
            if ds2:extra.append([r.id,r.lag,k,r.y-np.mean([bool(z.mask6&r.origin) for z in ds2])])
z=pd.DataFrame(extra,columns='id lag type v'.split())
res=[]
for (k,l),h in z.groupby(['type','lag']):
    res.append([k,l,len(h),h.id.nunique(),h.v.mean(),*ci(boot(h))])
pd.DataFrame(res,columns='type lag events students estimate lo hi'.split()).to_csv('checks.csv',index=False)
# Student-disjoint validation with predictions restricted to the second block
from sklearn.model_selection import GroupKFold
orig=te.copy();result=[]
for mode in ['time','disjoint']:
    aa=np.zeros(y.shape,float);bb=aa.copy()
    if mode=='time':aa[orig]=a;bb[orig]=b
    else:
        for ii,jj in GroupKFold(5).split(x,groups=pid):
            tr=(w==0)&np.isin(pid,pid[ii]);te=(w==1)&np.isin(pid,pid[jj])
            assert not set(pid[tr])&set(pid[te])
            aa[te]=fit(x);bb[te]=fit(np.c_[x,prev])
    assert np.all(aa[orig]>0)
    for k,pp in [('history',bb[orig]),('selective',np.where(x[orig,:6]==0,bb[orig],aa[orig]))]:
        gain=loss(aa[orig])-loss(pp)
        result.append([mode,k,loss(aa[orig]).mean(),loss(pp).mean(),gain.mean(),*ci(boot(pd.DataFrame(dict(id=pid[orig],v=gain.mean(1)))) )])
pd.DataFrame(result,columns='split model base loss gain lo hi'.split()).to_csv('transfer.csv',index=False)
def contrast(l):
    return z.query("type=='aligned' and lag==@l")
c2,c3=contrast(2),contrast(3)
print('aligned 2 minus 3', c2.v.mean()-c3.v.mean(),ci(boot(c2)-boot(c3)))
