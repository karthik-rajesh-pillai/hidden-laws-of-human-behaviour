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
for n in [1,2]:
    f=d.groupby('dayid')[['beep','ok','study','IV01_01']].shift(-n)
    valid=f.beep.eq(d.beep+n)&f.ok.eq(True)&(f.IV01_01>d.IV01_01)
    d['y'+str(n)]=f.study.where(valid)
    d['lag'+str(n)]=(f.IV01_01-d.IV01_01)/3600
mot=['interest','obligation']
base=d[d.ok&d.study.eq(1)&d.beep.lt(5)&d.DS03.between(1,5)].dropna(subset=mot+tasks).copy()
base['observed']=base.y1.notna().astype(float)
a=base.dropna(subset=['y1']).copy()
b=a[(a.y1==0)&(a.beep<=3)].dropna(subset=['y2']).copy()
print('n raw / people / eligible / next / next people / break / break people',len(d),d.id.nunique(),len(base),len(a),a.id.nunique(),len(b),b.id.nunique())
print('lag in hours',a.lag1.quantile([0,.25,.5,.75,1]).to_dict())
print('break counts',b.y2.sum(),len(b),'next study',a.y1.sum())
print('jointly high',((a.interest>=5)&(a.obligation>=5)).sum(),'corr',a.interest.corr(a.obligation))
summary=[]
for label,q,y in [('next',a,'y1'),('break',b,'y2')]:
    for (ii,oo),x in q.groupby([q.interest>=5,q.obligation>=5]):
        summary.append([label,ii,oo,len(x),x.id.nunique(),x[y].mean()])
pd.DataFrame(summary,columns='target interest_high obligation_high n people rate'.split()).to_csv('raw_rates.csv',index=False)
result=[]
def within(q,label,y,group='id',ratings=mot,controls=True):
    q=q.dropna(subset=ratings).copy()
    q=q[q.groupby(group)[y].transform('size')>1]
    X=q[ratings].astype(float)
    if controls:
        z=pd.get_dummies(q[['beep','day0','DS03']].astype(str),drop_first=True,dtype=float)
        X=pd.concat([X,z,q[tasks]],axis=1)
    xx=(X-X.groupby(q[group]).transform('mean')).to_numpy()
    yy=(q[y]-q.groupby(group)[y].transform('mean')).to_numpy()
    assert np.linalg.matrix_rank(xx[:,:2])==2
    beta=np.linalg.lstsq(xx,yy,rcond=None)[0]
    e=yy-xx@beta
    scores=pd.DataFrame(xx*e[:,None]).groupby(q.id.to_numpy()).sum().to_numpy()
    G=len(scores);n=len(q);rank=np.linalg.matrix_rank(xx)
    bread=np.linalg.pinv(xx.T@xx)
    vc=bread@(scores.T@scores)@bread*(G/(G-1))*((n-1)/(n-rank-q[group].nunique()))
    for j,r in enumerate(ratings):
        se=np.sqrt(vc[j,j]);half=t.ppf(.975,G-1)*se
        result.append([label,r,n,G,beta[j],beta[j]-half,beta[j]+half])
within(a,'unadjusted','y1',controls=False)
within(a,'primary','y1')
within(a[a.DS02_01==0],'no lecture','y1')
within(a,'same day','y1','dayid')
within(a[a.lag1.between(1.5,2.5)],'90-150 minutes','y1')
within(a[a.noncompliance_esm==0],'regular responders','y1')
within(a,'four ratings','y1',ratings=mot+['enjoyment','importance'])
within(base,'next observed','observed')
within(b,'after break','y2')
for w in (0,1):within(a[a.week==w],'week '+str(w+1),'y1')
est=pd.DataFrame(result,columns='analysis item n people coefficient low high'.split())
est.to_csv('within.csv',index=False);print(est.round(4).to_string(index=False))
# Prospective evaluation. Neither student means nor subsequent response times enter forecasts.
X=pd.get_dummies(a[['beep','dow','DS03']].astype(str),dtype=float)
X=pd.concat([X,a[tasks]],axis=1)
tr=a.week.eq(0);te=~tr
for k in ['beep','dow','DS03']:assert set(a.loc[te,k])<=set(a.loc[tr,k])
def forecast(cols):
    Z=pd.concat([X,a[cols]],axis=1)
    model=LogisticRegression(C=1,max_iter=1500,tol=1e-9).fit(Z[tr],a.loc[tr,'y1'])
    return model.predict_proba(Z[te])[:,1]
out=[]
def score(p):
    y=a.loc[te,'y1'].to_numpy()
    return np.c_[-np.log2(np.where(y,p,1-p)),(y==(p>=.5)).astype(float),(y-p)**2]
s0=score(forecast([]))
print('week1/2 rows and people',tr.sum(),te.sum(),a[tr].id.nunique(),a[te].id.nunique(),len(set(a[te].id)-set(a[tr].id)))
for name,cols in [('context',[]),('add interest',['interest']),('add obligation',['obligation']),('add both',mot)]:
    ss=score(forecast(cols))
    z=pd.DataFrame(dict(diff=s0[:,0]-ss[:,0],n=1),index=a.loc[te,'id']).groupby(level=0).sum().to_numpy()
    rng=np.random.default_rng(208);bs=z[rng.integers(len(z),size=(3000,len(z)))].sum(1)
    out.append([name,*ss.mean(0),np.mean(s0[:,0]-ss[:,0]),*np.quantile(bs[:,0]/bs[:,1],[.025,.975])])
f=pd.DataFrame(out,columns='model bits accuracy brier gain low high'.split());f.to_csv('forecast.csv',index=False);print(f.round(5).to_string(index=False))
exec(compile(open('extension.py').read(),'extension.py','exec'))
