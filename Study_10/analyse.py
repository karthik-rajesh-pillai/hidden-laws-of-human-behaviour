import hashlib, numpy as np, pandas as pd
from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile
urls={'messages.gz':'https://snap.stanford.edu/data/CollegeMsg.txt.gz'}
for m,s in [('09',''),('10','2')]:
    urls['bike'+s+'.zip']='https://s3.amazonaws.com/tripdata/JC-2024'+m+'-citibike-tripdata.csv.zip'
    urls['chi'+s+'.zip']='https://divvy-tripdata.s3.amazonaws.com/2024'+m+'-divvy-tripdata.zip'
for entry in Path('sources.sha256').read_text().splitlines():
    digest,file=entry.split()
    if not Path(file).exists():urlretrieve(urls[file],file)
    assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==digest
rows=[];profiles=[];paired=[]
def hist(minute,ids,w=None):
    return np.bincount(60*ids+minute,weights=w,minlength=(ids.max()+1)*60).reshape(-1,60)
def calc(label,part,A):
    for minute,val in enumerate(A.sum(0)/A.sum()):profiles.append([label,part,minute,val])
    obj={}
    for name,centres in [('quarter',[0,15,30,45]),('hour',[0]),('half',[30]),('odd',[15,45])]:
        def num(ds):return A[:,[(k+i)%60 for k in centres for i in ds]].sum(1)
        central=num([0])
        for metric,x,y in [('local',central,num([-2,-1,1,2])/4),('five',central,num([-10,-5,5,10])/4),('before',num(range(-5,0)),num(range(5)))]:
            ratio=x.sum()/y.sum();influence=(x-ratio*y)/y.sum()
            se=np.linalg.norm(influence)
            rows.append([label,part,name,metric,len(A),x.sum()/A.sum(),ratio,ratio-1.96*se,ratio+1.96*se])
            obj[name,metric]=ratio,influence
    return obj
for city,prefix in [('Divvy','chi'),('Citi','bike')]:
    files=[]
    for suff in ['','2']:
        with ZipFile(prefix+suff+'.zip') as z:
            path,=[v for v in z.namelist() if '/' not in v and v.endswith('.csv')]
            files.append(pd.read_csv(z.open(path),usecols=['ride_id','started_at','ended_at']))
    f=pd.concat(files,ignore_index=True)
    for col in ['started_at','ended_at']:f[col]=pd.to_datetime(f[col],format='ISO8601',errors='coerce')
    print(city,'raw',len(f),'duplicates',f.ride_id.duplicated().sum())
    f=f.drop_duplicates('ride_id')
    f=f.loc[(f.ended_at>f.started_at)&(f.started_at>='2024-09-01')&(f.started_at<'2024-11-01')]
    print(city,'used',len(f))
    day=(f.started_at.dt.normalize()-pd.Timestamp('2024-09-01')).dt.days.to_numpy()
    H=[hist(f[c].dt.minute.to_numpy(),day) for c in ['started_at','ended_at']]
    dates=pd.date_range('2024-09-01',periods=61)
    for part,keep in [('all',dates.year==2024),('Sep',dates.month==9),('Oct',dates.month==10),('weekday',dates.weekday<5),('weekend',dates.weekday>=5)]:
        start,end=[calc(city+' '+kind,part,h[keep]) for h,kind in zip(H,['start','end'])]
        for k in start:
            delta=end[k][0]-start[k][0];se=np.linalg.norm(end[k][1]-start[k][1])
            paired.append([city,part,*k,delta,delta-1.96*se,delta+1.96*se])
m=pd.read_csv('messages.gz',sep=r'\s+',header=None)
ts=pd.to_datetime(m[2],unit='s',utc=True)
print('Messages',len(m))
calc('Messages','all',hist(ts.dt.minute.values,pd.factorize(ts.dt.date)[0]))
import core
a=core.a
v=a.loc[(a.start>0)&(a.c!=50)&(a.c.shift()!=50)]
print('ATUS changes',len(v),v.id.nunique())
calc('ATUS','all',hist(v.start.values%60,pd.factorize(v.id)[0],v.TUFNWGTP.values))
pd.DataFrame(rows,columns='source part centre metric clusters share ratio low high'.split()).to_csv('ratios.csv',index=False)
pd.DataFrame(profiles,columns='source part minute share'.split()).to_csv('profiles.csv',index=False)
pd.DataFrame(paired,columns='system part centre metric end_minus_start low high'.split()).to_csv('paired.csv',index=False)
# First returns among spells still away after 180 minutes through 240 inclusive.
i=np.flatnonzero((a.end.values+240<1440)&(a.c.values!=50))
t=a.id.values[i]*1440+a.end.values[i]
b=np.searchsorted(a.time.values,t+240,side='right')-1
i=i[(a.nexttime.values[i]>t+180)&(a.bad.values[b]==a.bad.values[i])]
assert len(i)==324037
delay=a.nexttime.values[i]-a.id.values[i]*1440-a.end.values[i]
off=a.end.values[i]%15
w=a.TUFNWGTP.values[i]
out=[]
for label,mask in [('all',off>=0),('on',off==0),('off',off!=0),('off5',off%5!=0)]:
    for lag in range(181,241):
        out.append([label,lag,mask.sum(),(mask&(delay==lag)).sum(),w[mask&(delay==lag)].sum()/w[mask].sum()])
pd.DataFrame(out,columns='group lag eligible returns rate'.split()).to_csv('elapsed.csv',index=False)
raw=core.raw
raw['bike']=(raw.c==18)&(raw.TEWHERE==17)
bike=raw.groupby(((raw.TUCASEID!=raw.TUCASEID.shift())|(raw.bike!=raw.bike.shift())).cumsum()).agg({'TUCASEID':'first','start':'first','end':'last','bike':'first'})
bike=bike.query('bike and start>0 and end<1440').join(core.r,on='TUCASEID')
print('Bike diary',len(bike),bike.TUCASEID.nunique())
for side in ['start','end']:
    calc('Diary bike '+side,'all',hist(bike[side].values%60,pd.factorize(bike.TUCASEID)[0],bike.TUFNWGTP.values))
pd.DataFrame(rows,columns='source part centre metric clusters share ratio low high'.split()).to_csv('ratios.csv',index=False)
pd.DataFrame(profiles,columns='source part minute share'.split()).to_csv('profiles.csv',index=False)
# Compare same off-grid origins, all neighboring lags also observed
out=[]
for name,keep in [('all',off>=0),('on',off==0),('off',off!=0),('off5',off%5!=0)]:
    for baseline in [[235,230],[239,238,237,236],[225,210,195]]:
        x=w*keep*(delay==240);y=w*keep*np.isin(delay,baseline)/len(baseline)
        r=x.sum()/y.sum();u=np.bincount(a.id.values[i],weights=x-r*y)
        se=np.linalg.norm(u)/y.sum()
        out.append([name,' '.join(map(str,baseline)),r,r-1.96*se,r+1.96*se])
pd.DataFrame(out,columns='group baseline ratio low high'.split()).to_csv('lags.csv',index=False)
