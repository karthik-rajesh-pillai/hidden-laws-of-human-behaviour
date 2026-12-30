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
for L in [180,120,60]:
    f=build(L)
    print(L,len(f),f.id.nunique(),flush=True)
    k=['origin','current','hour','weekend']
    f['agebin']=f.age//15
    low=f.n.eq(1);high=f.n.ge(7)
    contrast(f,'raw',low,high,[])
    contrast(f,'balanced',low,high,k)
    contrast(f,'seven',low,f.n.eq(7),k)
    contrast(f,'age',f.n.between(2,3),f.n.ge(4),k+['agebin'])
    contrast(f,'opportunity',low,high,k,'move')
    h=f[f.move==1]
    contrast(h,'destination',h.n.eq(1),h.n.ge(7),k,'first')
    if L==180:
        summary=[]
        for n,g in f.groupby(f.n.clip(upper=8)):
            summary.append([n,len(g),g.id.nunique(),*[np.average(g[v],weights=g.w) for v in ['y','move','first']],np.average(g.loc[g.move==1,'first'],weights=g.loc[g.move==1,'w'])])
        pd.DataFrame(summary,columns='n events people return_rate move first given_move'.split()).to_csv('counts.csv',index=False)
        for name,sel in [('early',f.year<=2015),('late',f.year>=2016),('noTravel',(f.origin!=18)&(f.current!=18)),('noPersonal',(f.origin!=1)&(f.current!=1))]+[('origin'+str(x),f.origin==x) for x in sorted(f.origin.unique())]:
            contrast(f,name,low&sel,high&sel,k)
pd.DataFrame(rows,columns='lag test outcome events people cells low high diff lower upper'.split()).to_csv('effects.csv',index=False)
# Exploratory tests after the planned analysis
rows=[]
for direction in ['forward','reverse']:
    L=180
    if direction=='reverse':
        a=a.iloc[::-1].copy()
        a['start'],a['end']=1440-a.end,1440-a.start
        a['id']=pd.factorize(a[K])[0]
        a['time']=a.id*1440+a.start
        a['nexttime']=a.groupby(['id','c']).time.shift(-1).fillna(1e12)
        a['bad']=(a.c==50).cumsum()
    f=build(L)
    if direction=='reverse':f.hour=(7-f.hour)%24
    f['later']=f.y-f['first']
    f['agebin']=f.age//15
    for name,low,high,keys in [('seven',f.n.eq(1),f.n.eq(7),k),('many',f.n.eq(1),f.n.ge(7),k),('age',f.n.between(2,3),f.n.ge(4),k+['agebin'])]:
        for target in ['first','later','y','move']:
            contrast(f,direction+'_'+name,low,high,keys,target)
        if name=='seven' and direction=='forward':
            for per,sel in [('early',f.year<=2015),('late',f.year>=2016),('noTravel',(f.origin!=18)&(f.current!=18)),('noPersonal',(f.origin!=1)&(f.current!=1))]:
                for target in ['first','later','y']:
                    contrast(f,per,low&sel,high&sel,keys,target)
pd.DataFrame(rows,columns='lag test outcome events people cells low high diff lower upper'.split()).to_csv('paths.csv',index=False)
