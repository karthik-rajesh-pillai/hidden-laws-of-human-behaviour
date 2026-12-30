import hashlib, numpy as np, pandas as pd
from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile
urls={}
for m,s in [('09',''),('10','2')]:
    urls['bike'+s+'.zip']='https://s3.amazonaws.com/tripdata/JC-2024'+m+'-citibike-tripdata.csv.zip'
    urls['chi'+s+'.zip']='https://divvy-tripdata.s3.amazonaws.com/2024'+m+'-divvy-tripdata.zip'
for entry in Path('sources.sha256').read_text().splitlines():
    digest,file=entry.split()
    if not Path(file).exists():urlretrieve(urls[file],file)
    assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==digest
def load(prefix):
    parts=[]
    for suffix in ['','2']:
        with ZipFile(prefix+suffix+'.zip') as z:
            file,=[x for x in z.namelist() if '/' not in x and x.endswith('.csv')]
            parts.append(pd.read_csv(z.open(file),usecols='ride_id started_at ended_at start_station_id end_station_id rideable_type member_casual'.split(),dtype=str))
    a=pd.concat(parts,ignore_index=True).drop_duplicates('ride_id')
    s=pd.to_datetime(a.started_at,format='ISO8601',errors='coerce')
    e=pd.to_datetime(a.ended_at,format='ISO8601',errors='coerce')
    t=np.floor((e-s).dt.total_seconds()/60+0.5)
    valid=t.between(1,120)&s.between('2024-09-01','2024-11-01',inclusive='left')&a.rideable_type.isin(['electric_bike','classic_bike'])&a.member_casual.isin(['member','casual'])
    g=(a.rideable_type=='electric_bike')*4+(a.member_casual=='member')*2+(s.dt.weekday>=5)*1
    y=(a.start_station_id==a.end_station_id).astype(int).where(a.start_station_id.notna()&a.end_station_id.notna(),-1)
    print(prefix,len(a),valid.sum(),flush=True)
    return pd.DataFrame(dict(t=t,g=g,y=y,day=s.dt.dayofyear,minute=s.dt.minute)).loc[valid].astype('int64')
a=load('chi');b=load('bike')
train=a[a.day<=274];cal=a[a.day.between(275,284)];test=a[a.day>=285]
assert len(train)+len(cal)+len(test)==len(a) and train.day.nunique()==30 and test.day.nunique()==21
print('train cal test external',*[len(d) for d in [train,cal,test,b]])
def hist(d):return np.bincount(d.g*120+d.t-1,minlength=8*120).reshape(8,120)
prior=hist(train)+.5;prior/=prior.sum(1,keepdims=True)
rate=(hist(train[train.y==1])+1)/(hist(train[train.y>=0])+2)
T=np.arange(1,121)
grids=np.array([1,5,15])
def roundto(t,h,k,up=False):
    return np.maximum(((t+h+np.where(up,k-1,k//2))//k)*k-h,k-h%k)
H=np.arange(15)[:,None,None]
R=np.arange(136)[None,:,None]
mapping=np.array([roundto(T,H,k)==R for k in grids])
# likelihood given clean duration prior, observed phase, report and grid
lik=np.einsum('khrt,gt->ghrk',mapping,prior)
def simulate(df,seed,mix,up=False):
    rng=np.random.default_rng(seed)
    g,t,day,y=[df[k].to_numpy() for k in ['g','t','day','y']]
    mode=rng.integers(0,2,len(g));h=mode*(df.minute.values%15)
    k=rng.choice(grids,size=len(g),p=mix)
    r=roundto(t,h,k,up)
    assert r.min()>0 and r.max()<136
    return g,t,day,y,mode,h,r
mix=[.4,.35,.25]
g,_,_,_,_,h,r=simulate(cal,121,mix)
L=lik[g,h,r]
p=np.ones(3)/3
for it in range(400):
    z=L*p;z/=z.sum(1,keepdims=True)
    new=z.mean(0)
    if np.max(abs(new-p))<1e-10:break
    p=new
print('fit',p,'iterations',it+1,flush=True)
pd.DataFrame(dict(grid=grids,simulated=mix,estimated=p)).to_csv('mixture.csv',index=False)
def posterior(weights):
    A=prior[:,None,None,:]*np.einsum('k,khrt->hrt',weights,mapping)
    return A/np.maximum(A.sum(-1,keepdims=True),1e-100)
P=posterior(p)
impossible=P.sum(-1)==0
P[impossible,119]=1
cdf=P.cumsum(-1)
med=(cdf>=.5).argmax(-1)+1
lo=(cdf>=.05).argmax(-1)+1
hi=(cdf>=.95).argmax(-1)+1
change=1-(P*(T==R)).sum(-1)
risk=np.einsum('ghrt,gt->ghr',P,rate)
results=[];routes=[];distrib=[];checks=[]
def ci(x,day):
    mean=x.mean();se=np.linalg.norm(np.bincount(day,weights=x-mean))/len(x)
    return [mean,mean-1.96*se,mean+1.96*se]
def loss(p,y):return -np.log(np.where(y,p,1-p))
def tv(x,y):return np.abs(x-y).sum()/2
for city,df,seed in [('Chicago',test,122),('JC',b,123)]:
 for scenario,probs,up in [('main',mix,False),('light',[.8,.15,.05],False),('clean',[1.,0.,0.],False),('ceiling',mix,True)]:
    g,t,days,y,mode,h,r=simulate(df,seed,probs,up)
    I=(g,h,r)
    print(city,scenario,"outside support",impossible[I].sum(),flush=True)
    assert up or not impossible[I].any()
    assert np.all(P.sum(-1)[I]>.9999)
    pred=med[I];raw=np.abs(r-t);err=np.abs(pred-t)
    w=hi[I]-lo[I];cov=(lo[I]<=t)&(t<=hi[I])
    cp=change[I];flag=cp>=.5;actual=r!=t
    for label,sel in [('all',g>=0),('duration',mode==0),('stop',mode==1)]:
        avg=lambda v:v[sel].mean()
        results.append([city,scenario,label,sel.sum(),avg(raw),avg(err),*ci((raw-err)[sel],days[sel]),avg(cov),avg(w),avg(actual),avg(flag),avg(flag&actual)/avg(flag) if avg(flag) else np.nan,avg(flag&actual)/avg(actual) if avg(actual) else np.nan,avg((cp-actual)**2),avg(err<raw),avg(err>raw)])
    ok=y>=0;yy=y[ok]
    baseline=rate[g,np.minimum(r,120)-1][ok]
    plug=rate[g,pred-1][ok];marg=risk[I][ok];oracle=rate[g,t-1][ok]
    routes.append([city,scenario,len(yy),yy.mean(),*[loss(k,yy).mean() for k in [baseline,plug,marg,oracle]],*ci(loss(baseline,yy)-loss(marg,yy),days[ok])])
    dist=lambda x:np.bincount(x,minlength=136)[1:]/len(x)
    mass=np.bincount((g*15+h)*136+r,minlength=8*15*136).reshape(8,15,136)/len(t)
    inferred=np.r_[np.einsum('ghr,ghrt->t',mass,P),np.zeros(15)]
    distrib.append([city,scenario,*[tv(dist(t),u) for u in [dist(r),dist(pred),inferred]],*[v[14::15].sum() for v in [dist(t),dist(r),dist(pred),inferred]]])
    if scenario=='main':
        for name,sel in [('unchanged',~actual),('altered',actual),('reported15',r==15),('short',t<=5),('long',t>=30)]:
            checks.append([city,name,sel.sum(),raw[sel].mean(),err[sel].mean(),cov[sel].mean(),np.mean(t[sel]),np.mean(pred[sel])])
for name,rows,cols in [('metrics',results,'city scenario format n raw corrected gain lower upper coverage width altered flagged precision recall brier helped harmed'),('classification',routes,'city scenario n frequency raw median posterior clean gain lower upper'),('histograms',distrib,'city scenario tv_raw tv_median tv_posterior true_round raw_round median_round posterior_round'),('subgroups',checks,'city group n raw corrected coverage mean_true mean_pred')]:
    pd.DataFrame(rows,columns=cols.split()).to_csv(name+'.csv',index=False)
# Exploratory comparisons after the main analysis
out=[]
for city,df,seed in [('Chicago',test,122),('JC',b,123)]:
    for scenario in ['main','unknown10','durationDependent']:
        g,t,days,y,mode,h,r=simulate(df,seed,mix)
        rng=np.random.default_rng(seed+80)
        if scenario=='unknown10':
            k=rng.choice([1,5,10],size=len(t),p=mix)
            r=roundto(t,mode*(df.minute.values%10),k)
        if scenario=='durationDependent':
            u=rng.random(len(t))
            k=np.where(t<=10,np.where(u<.8,1,5),np.where(u<.2,1,np.where(u<.5,5,15)))
            r=roundto(t,h,k)
        I=(g,h,r)
        mass=np.bincount((g*15+h)*136+r,minlength=8*15*136).reshape(8,15,136)/len(t)
        prioronly=np.r_[(np.bincount(g,minlength=8)/len(g))@prior,np.zeros(15)]
        inferred=np.r_[np.einsum('ghr,ghrt->t',mass,P),np.zeros(15)]
        raw=np.abs(t-r);adj=np.abs(t-med[I])
        out.append([city,scenario,raw.mean(),adj.mean(),np.mean((t>=lo[I])&(t<=hi[I])),tv(dist(t),prioronly),tv(dist(t),dist(r)),tv(dist(t),dist(med[I])),tv(dist(t),inferred),impossible[I].sum()])
pd.DataFrame(out,columns='city scenario raw median coverage tv_prior tv_raw tv_median tv_posterior outside'.split()).to_csv('extra.csv',index=False)
