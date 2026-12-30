"""Reporting method and temporal alignment."""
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
r=r[r.TUYEAR.between(2015,2025)&(r.TUYEAR!=2020)].set_index(K)
a=read('act','TUCASEID TUACTIVITY_N TUACTDUR24 TRTIER1P TUDURSTOP','8d2540316e04f7840f27cbe71f49fcab24688d8aeeec42ddad1c3b3ea052a2db')
a=a[a[K].isin(r.index)].sort_values([K,'TUACTIVITY_N'])
assert r.index.is_unique and (r.TUFNWGTP>0).all() and not a.duplicated([K,'TUACTIVITY_N']).any()
assert a.groupby(K).TUACTDUR24.sum().eq(1440).all()
print(len(r),len(a))
a=a.rename(columns={'TRTIER1P':'c','TUACTDUR24':'d','TUDURSTOP':'m'})
a=a[a.d>0].join(r,on=K);a['end']=a.groupby(K).d.cumsum();a['start']=a.end-a.d
a['w']=a.TUFNWGTP/1e7
a['p']=np.where(a.TUYEAR<2020,'early','recent')
print(a.groupby(['p','m']).size())
f=a[(a.start>0)&(a.end<1440)&(a.c!=50)&a.m.isin([1,2])].copy()
f['clock']=(f.end%15==0).astype(float)
f['span']=(f.d%15==0).astype(float)
f['minute']=f.start%60;f['hr']=f.start//60;f['band']=f.d//30
f['phase']=f.start%15
out=[]
def compare(g,label,keys):
    z=g.copy()
    z['cell']=z.groupby(keys,sort=False).ngroup() if keys else 0
    z['x']=z.w*z.clock;z['y']=z.w*z.span
    agg=z.groupby(['cell','m'])[['w','x','y']].sum().unstack().dropna()
    z=z[z.cell.isin(agg.index)]
    w=agg.w
    h=w[1]*w[2]/(w[1]+w[2]);h/=h.sum()
    for var,col in [('clock','x'),('span','y')]:
        mu=agg[col]/w
        rates=mu.T@h;diff=rates[2]-rates[1]
        t=z.join(pd.DataFrame(dict(h=h,l=mu[1],u=mu[2],wl=w[1],wu=w[2])),on='cell')
        residual=np.where(t.m==2,(t[var]-t.u)/t.wu,-(t[var]-t.l)/t.wl)
        # Linearize both cell means AND the harmonic weights. Within-diary
        # cells have exactly zero residual sum, leaving between-diary variation.
        mass_term=(t.u-t.l-diff)*np.where(t.m==2,t.wl/t.wu,t.wu/t.wl)/(t.wl+t.wu)
        se=np.linalg.norm((t.h*t.w*(residual+mass_term)).groupby(t[K]).sum())
        out.append([period,label,var,len(t),t[K].nunique(),len(h),rates[1],rates[2],diff,diff-1.96*se,diff+1.96*se])
for period,x in f.groupby('p'):
    g=x[x.phase!=0]
    assert (g.clock*g.span==0).all()
    print(period,len(x),len(g),g[K].nunique(),g.m.value_counts().to_dict(),flush=True)
    for label,keys in [('raw',[]),('diary',[K]),('same',[K,'c']),('context',['minute','hr','c','band']),('sameBand',[K,'c','band'])]:
        compare(g,label,keys)
    compare(g[g.start%5!=0],'off5',[K,'c'])
    compare(g[g.c==18],'travel',[K])
    compare(g[g.c!=18],'noTravel',[K,'c'])
    for year,z in g.groupby('TUYEAR'):compare(z,str(year),[K,'c'])
    compare(x[x.phase==0],'aligned',[K,'c'])
pd.DataFrame(out,columns='period match outcome n diaries cells duration stop diff low high'.split()).to_csv('contrasts.csv',index=False)
# Recover exact Study 10 sequences and count methods between the two boundaries.
a=a[a.p=='recent'].copy()
a['nonDuration']=(a.m!=1).astype(int)
a['stop']=(a.m==2).astype(int)
a['idx']=np.arange(len(a))
b=a.groupby(((a.c!=a.c.shift())|(a[K]!=a[K].shift())).cumsum()).agg({K:'first','start':'first','end':'last','c':'first','idx':'last','w':'first'})
b['time']=pd.factorize(b[K])[0]*1440+b.start
b['next']=b.groupby([K,'c']).time.shift(-1).fillna(1e12)
i=np.flatnonzero((b.end.values+240<1440)&(b.c.values!=50))
t=b.time.values[i]+b.end.values[i]-b.start.values[i]
j=np.searchsorted(b.time.values,t+240,side='right')-1
bad=(b.c==50).cumsum().values
ok=(b.next.values[i]>t+180)&(bad[i]==bad[j])
i,t=i[ok],t[ok];assert len(i)==324037
delay=b.next.values[i]-t
starts=b.end.values[i]
res=[]
for tag,mask in [('all',starts>=0),('on',starts%15==0),('off',starts%15!=0),('off5',starts%5!=0)]:
 for l in [195,210,225,230,235,240]:
    keep=mask&(delay==l)
    left=b.idx.values[i[keep]]
    right=b.idx.values[np.searchsorted(b.time.values,t[keep]+l)-1]
    wt=b.w.values[i[keep]]
    non=a.nonDuration.cumsum().values;stop=a.stop.cumsum().values
    only=non[right]==non[left];other=stop[right]==stop[left]
    assert (right>left).all()
    res.append([tag,l,len(left),only.sum(),np.average(only,weights=wt),np.average(~other,weights=wt),np.average(a.m.values[right]==1,weights=wt),np.average(right-left,weights=wt),sum(right-left==1),sum((right-left==1)&only),np.average((right-left==1)&only,weights=wt),sum((right-left>1)&only),wt[right-left>1].sum()/b.w.values[i[mask]].sum()])
pd.DataFrame(res,columns='origins lag returns all_duration_n all_duration_share any_stop_share last_duration_share mean_rows single single_duration single_weighted multi_duration multi_rate'.split()).to_csv('chains.csv',index=False)
# Post hoc decomposition. Keep the original risk set fixed.
ids=b[K].values[i]
left=b.idx.values[i]
# row ending at return is the last row of the preceding spell
right=b.idx.values[np.searchsorted(b.time.values,t+np.minimum(delay,240),side='left')-1]
count=right-left
wt=b.w.values[i]
out=[]
for label,mask in [('off5',starts%5!=0),('all',starts>=0)]:
    for ref in [[195,210,225],[230,235]]:
        for name,m in [('any',count>=1),('multiple',count>=2),('single',count==1)]:
            x=wt*mask*m*(delay==240)
            y=wt*mask*m*np.isin(delay,ref)/len(ref)
            delta=(x.sum()-y.sum())/wt[mask].sum()
            v=pd.Series(x-y-wt*mask*delta).groupby(ids).sum()
            se=np.linalg.norm(v)/wt[mask].sum()
            out.append([label,ref[0],name,x.sum()/wt[mask].sum(),y.sum()/wt[mask].sum(),delta,delta-1.96*se,delta+1.96*se])
pd.DataFrame(out,columns='group baseline component minute240 mean_reference difference low high'.split()).to_csv('decomposition.csv',index=False)
