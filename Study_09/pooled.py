"""Study 09. Historical and test periods, excluding 2020."""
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
r=r[(r.TUYEAR<=2019)|r.TUYEAR.between(2021,2025)].set_index(K)
a=read('act','TUCASEID TUACTIVITY_N TUACTDUR24 TRTIER1P','8d2540316e04f7840f27cbe71f49fcab24688d8aeeec42ddad1c3b3ea052a2db')
a=a[a[K].isin(r.index)].sort_values([K,'TUACTIVITY_N'])
assert r.index.is_unique and (r.TUFNWGTP>0).all() and not a.duplicated([K,'TUACTIVITY_N']).any()
assert a.groupby(K).TUACTDUR24.sum().eq(1440).all()
print('All diaries',len(r),len(a),flush=True)
a=a.rename(columns={'TRTIER1P':'c','TUACTDUR24':'d'})
# Compute time before excluding unclassifiable activity codes.
a['end']=a.groupby(K).d.cumsum()
assert a.c.isin([*range(1,17),18,50]).all()
a=a[a.d>0].copy()
a['start']=a.end-a.d
a=a.groupby(((a.c!=a.c.shift())|(a[K]!=a[K].shift())).cumsum(),sort=False).agg({K:'first','start':'first','end':'last','c':'first'})
a['id']=pd.factorize(a[K])[0]
a['time']=a.id*1440+a.start
a['nexttime']=a.groupby(['id','c']).time.shift(-1).fillna(1e12)
a['bad']=(a.c==50).cumsum()
a=a.join(r,on=K)
print('spells',len(a),a.c.unique())
def build(L):
    i=np.flatnonzero((a.end.values+L+60<1440)&(a.c.values!=50))
    t=a.time.values[i]+a.end.values[i]-a.start.values[i]+L
    j=np.searchsorted(a.time.values,t,side='right')-1
    b=np.searchsorted(a.time.values,t+60,side='right')-1
    keep=(a.nexttime.values[i]>t)&(a.bad.values[b]==a.bad.values[i])
    i,j,b,t=i[keep],j[keep],b[keep],t[keep]
    assert (a.id.values[i]==a.id.values[b]).all() and (j>i).all()
    f=pd.DataFrame(dict(id=a.id.values[i],origin=a.c.values[i],current=a.c.values[j],hour=(t//60+4)%24,weekend=np.isin(a.TUDIARYDAY.values[i],[1,7]),year=a.TUYEAR.values[i],w=a.TUFNWGTP.values[i]/1e7,n=j-i,age=t-a.time.values[j],y=(a.nexttime.values[i]<=t+60).astype(float),move=(b>j).astype(float),first=((b>j)&(a.c.values[np.minimum(j+1,len(a)-1)]==a.c.values[i])).astype(float)))
    assert (f.y<=f.move).all() and (f['first']<=f.y).all()
    f["switches"]=b-j;f["case"]=a[K].values[i];f["delay"]=a.nexttime.values[i]-t;f["duration"]=a.end.values[i]-a.start.values[i]
    return f
rows=[]
def contrast(f,label,low,high,keys,outcome='y'):
    g=f.loc[low|high,['id','w',outcome]+keys].copy()
    g['h']=high[low|high].astype(int)
    g['cell']=g.groupby(keys,sort=False).ngroup() if keys else 0
    g['wy']=g.w*g[outcome]
    sums=g.groupby(['cell','h'])[['w','wy']].sum().unstack().dropna()
    g=g[g.cell.isin(sums.index)]
    w=sums.w;mu=sums.wy/w
    mass=w[0]*w[1]/(w[0]+w[1]);mass/=mass.sum()
    means=mu.T@mass
    z=g.merge(pd.DataFrame(dict(m=mass,lo=mu[0],hi=mu[1],wl=w[0],wh=w[1])),left_on='cell',right_index=True)
    u=z.m*z.w*np.where(z.h==1,(z[outcome]-z.hi)/z.wh,-(z[outcome]-z.lo)/z.wl)
    se=np.sqrt((u.groupby(z.id).sum()**2).sum())
    delta=means[1]-means[0]
    rows.append([L,label,outcome,len(g),g.id.nunique(),len(sums),*means,delta,delta-1.96*se,delta+1.96*se])
