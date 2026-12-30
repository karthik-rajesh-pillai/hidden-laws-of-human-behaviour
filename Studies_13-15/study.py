"""Predicting departures from recent venue history, studies 13-15."""
import numpy as np,pandas as pd,hashlib
from pathlib import Path
from zipfile import ZipFile
from urllib.request import urlretrieve
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from threadpoolctl import threadpool_limits
threadpool_limits(1)
urls={k+'.zip':'https://networks.skewed.de/net/foursquare_nyc_tokyo/files/'+k+'.csv.zip' for k in ['NYC','TKY']}
urls['gow.gz']='https://snap.stanford.edu/data/loc-gowalla_totalCheckins.txt.gz'
for line in Path('sources.sha256').read_text().splitlines():
    sha,file=line.split()
    if not Path(file).exists():urlretrieve(urls[file],file)
    assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==sha
def load(tag):
    if tag=='Gowalla':
        d=pd.read_csv('gow.gz',sep='\t',header=None,usecols=[0,1,4],names=['u','time','lat','lon','v'])
        users=np.unique(d.u)
        sampled=users[np.random.default_rng(1513).random(len(users))<.2]
        print('Gowalla original / sampled users',len(d),len(users),len(sampled),flush=True)
        d=d[d.u.isin(sampled)].copy()
        d.time=pd.to_datetime(d.time,utc=True).astype('int64')//10**9
    else:
        with ZipFile(tag+'.zip') as z:
            d=pd.read_csv(z.open('edges.csv'),usecols=[0,1,2])
            d.columns=['u','v','time']
    n=len(d)
    d=d.drop_duplicates(['u','time'],keep=False).sort_values(['u','time']).reset_index(drop=True)
    print(tag,n,len(d),d.u.nunique(),pd.to_datetime(d.time.min(),unit='s'),pd.to_datetime(d.time.max(),unit='s'),flush=True)
    assert d.time.max()<2e9 and d.time.min()>1e9
    return d
def feats(d,w,tag):
    u,v,t=d.u.values,d.v.values,d.time.values
    n=len(u);i=np.arange(n)
    age=d.groupby('u').cumcount().values
    prev=d.assign(pos=i).groupby(['u','v']).pos.diff().fillna(1e6).values
    outside=prev>w
    def rolling(x,k):
        c=np.r_[0,np.cumsum(x)]
        return c[i+1]-c[np.maximum(i+1-k,0)]
    # Add the new venue and remove the expired visit from the frequency table.
    before=np.zeros(n,int);after=np.zeros(n,int)
    for k in range(1,w):
        match=(v[k:]==v[:-k])&(u[k:]==u[:-k])
        before[k:]+=match;after[:-k]+=match
    change=np.diff(np.r_[0,np.arange(1,w+1)*np.log(np.arange(1,w+1))])
    # For expiring visit at i-w the other w-1 visits immediately after it remain.
    mod=change[before];mod[w:]-=change[after[:-w]]
    H=1-np.cumsum(mod)/(w*np.log(w))
    at=(age>=max(39,2*w-1))&(np.roll(u,-1)==u)
    at[-1]=False
    j=i[at]
    # Check a sample of entropy values against direct window counts.
    for a in j[::1000]:
        pp=np.unique(v[a-w+1:a+1],return_counts=True)[1]/w
        assert abs(H[a]+np.sum(pp*np.log(pp))/np.log(w))<1e-7
        assert outside[a+1]==(v[a+1] not in v[a-w+1:a+1])
    cut=pd.Timestamp('2010-07-01' if tag=='Gowalla' else '2012-11-01',tz='UTC').timestamp()
    # Rates of past outside events use rolling histories at each earlier event.
    new=dict(user=u[j],train=t[j+1]<cut,test=t[j]>=cut,y=outside[j+1]*1,leave=(v[j]!=v[j+1])*1,
        freq=rolling(outside,w)[j]/w,H=H[j],recent=rolling(outside,4)[j]/4,now=outside[j]*1,
        recurrence=before[j]/w,lag=np.minimum(prev[j],w+1)/w,repeat=(prev[j]==1)*1,
        priorRepeat=rolling(prev==1,w)[j]/w,depth=np.log1p(age[j]),priorNow=outside[j-1]*1)
    for label,sec in [('real',t),('round',((t+450)//900)*900)]:
        gap=sec[j]-sec[j-1]
        new[label+'gap']=np.log1p(gap/60)
        new[label+'speed']=np.log1p((sec[j]-sec[j-4])/240)
        new[label+'span']=np.log1p((sec[j]-sec[j-w+1])/(60*(w-1)))
        new[label+'pause']=(gap>=86400)*1
    return pd.DataFrame(new)
def logloss(y,p):return -np.log(np.where(y,p,1-p))
def interval(z,u):
    m=z.mean();se=np.linalg.norm(np.bincount(u,weights=z-m))/len(u)
    return m,m-1.96*se,m+1.96*se
def within(y,p,u):
    # Person-specific Mann-Whitney AUC including half-credit for ties
    r=pd.Series(p).groupby(u).rank().to_numpy()
    n=np.bincount(u);a=np.bincount(u,weights=y);b=n-a;ok=(a*b)>0
    return ((np.bincount(u,weights=y*r)-a*(a+1)/2)[ok]/(a*b)[ok]).mean(),ok.sum()
history=['freq'];seq=history+['H','recent','now','recurrence','lag','repeat','priorRepeat','depth','priorNow']
time=['real'+k for k in ['gap','speed','span','pause']]
X=seq+time
spec={'history':history,'entropy':['H'],'combined':history+['H'],'sequence':seq,'direct':X,'tree':X}
scores=[];diagnostics=[];coef=[];calibration=[];comparisons=[]
def fit(tr):
    models={}
    for name,keys in spec.items():
        if name=='tree':
            if w!=20:continue
            model=HistGradientBoostingClassifier(max_iter=70,max_leaf_nodes=15,min_samples_leaf=150,random_state=153,early_stopping=False)
        else:model=LogisticRegression(max_iter=500)
        models[name]=model.fit(tr[keys],tr.y)
    for key,sub,target in [('change',tr,'leave'),('conditional',tr[tr.leave==1],'y')]:
        models[key]=LogisticRegression(max_iter=500).fit(sub[X],sub[target])
    if w==20:
        for name in ['history','combined','direct','change','conditional']:
            model=models[name]
            for term,val in zip(['constant']+list(model.feature_names_in_),[model.intercept_[0]]+list(model.coef_[0])):coef.append([split,name,term,val])
    return models
def evaluate(te,tag,models):
    y=te.y.values;u=pd.factorize(te.user)[0]
    pred={name:model.predict_proba(te[list(model.feature_names_in_)])[:,1] for name,model in models.items()}
    pred['factor']=pred.pop('change')*pred.pop('conditional')
    if w==20:
        alt=te.copy()
        for k in time:alt[k]=te[k.replace('real','round')]
        pred['rounded']=models['direct'].predict_proba(alt[X])[:,1]
        pred['constant']=np.full(len(y),tr.y.mean())
    losses={name:logloss(y,p) for name,p in pred.items()}
    for name,p in pred.items():
        gain=losses['history']-losses[name]
        wa,n=within(y,p,u)
        scores.append([w,tag,name,len(te),len(set(u)),y.mean(),p.mean(),losses[name].mean(),*interval(gain,u),roc_auc_score(y,p),wa,n,np.mean((y-p)**2),pd.Series(gain).groupby(u).mean().mean()])
    for name,base in [('factor','direct'),('direct','sequence'),('rounded','direct'),('tree','direct')]:
        if name in losses:comparisons.append([w,tag,name,base,*interval(losses[base]-losses[name],u)])
    if w==20:
        for model,p in pred.items():
            for j in range(10):
                sel=np.minimum((p*10).astype(int),9)==j
                if sel.any():calibration.append([tag,model,j,sel.sum(),p[sel].mean(),y[sel].mean()])
        for name,sel in [('long',te.realpause==1),('short',te.realpause==0),('outside',te.now==1),('inside',te.now==0),('lowEntropy',te.H<.6),('highEntropy',te.H>=.9)]:
            if sel.sum():diagnostics.append([tag,name,sel.sum(),te.loc[sel,'user'].nunique(),te.loc[sel,'y'].mean(),te.loc[sel,'leave'].mean(),te.loc[sel&(te.leave==1),'y'].mean(),pred['direct'][sel].mean()])
    print(w,tag,len(te),te.user.nunique(),flush=True)
if __name__!="__main__": pass
else:
    D={k:load(k) for k in ['NYC','TKY','Gowalla']}
    for w in [20,10,40]:
        F=feats(D['NYC'],w,'NYC');tr=F[F.train];split='full'
        print('train',w,len(tr),tr.user.nunique(),flush=True)
        models=fit(tr);evaluate(F[F.test],'NYC',models)
        for tag in ['TKY','Gowalla']:
            B=feats(D[tag],w,tag);evaluate(B[B.test],tag,models);del B
        if w==20:
            split='held';ids=np.unique(F.user);hold=np.random.default_rng(153).permutation(ids)[:len(ids)//5]
            tr=F[F.train&~F.user.isin(hold)]
            evaluate(F[F.test&F.user.isin(hold)],'heldNYC',fit(tr))
        for name,rows,cols in [('scores',scores,'window cohort model n users observed predicted loss gain low high auc within users_auc brier equal_gain'),('contrasts',comparisons,'window cohort model baseline gain low high'),('calibration',calibration,'cohort model decile n forecast observed'),('groups',diagnostics,'cohort group n users outside change conditional predicted'),('coefficients',coef,'split model feature value')]:
            pd.DataFrame(rows,columns=cols.split()).to_csv(name+'.csv',index=False)
