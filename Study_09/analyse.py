import core as c
import pandas as pd,numpy as np
keys=['origin','current','hour','weekend']
c.L=180
f=c.build(180)
f['later']=f.y-f['first']
print(c.r.groupby('TUYEAR').size(),len(f),f.id.nunique(),f.n.eq(1).sum(),f.n.eq(7).sum())
def test(g,label,low=1,high=7,key=keys):
    l=g.n.eq(low) if low==1 else g.n.between(2,3)
    h=g.n.eq(high) if high>0 else g.n.ge(-high)
    for t in ['first','later','y','move']:
        c.contrast(g,label,l,h,key,t)
def save(name):
    out=pd.DataFrame(c.rows,columns='lag test outcome events diaries cells one many difference lower upper'.split())
    out['lo90']=out.difference-(out.upper-out.difference)*1.64485362695147/1.96
    out['hi90']=2*out.difference-out.lo90
    out.to_csv(name+'.csv',index=False);c.rows.clear()
test(f,'seven');test(f,'7plus',high=-7)
save('primary')
for y in range(2021,2026):
    test(f[f.year==y],str(y));test(f[f.year!=y],'omit'+str(y))
test(f.assign(w=1.),'equal')
test(f,'raw',key=[])
test(f.assign(agebin=f.age//15),'age',2,-4,keys+['agebin'])
test(f,'year_match',key=keys+['year'])
h=f[f.n.isin([1,7])].copy()
for i in sorted(h.origin.unique()):
    test(h[(h.origin!=i)&(h.current!=i)],'exclude'+str(i))
size=h.groupby(keys+['n']).size().unstack().fillna(0)
for n in [5,10,20]: test(h.merge(size[size.min(axis=1)>=n].reset_index()[keys]),'min'+str(n))
for n in [2,3,4,5,6,8,9,10]:test(f,'count'+str(n),high=n)
for n in [10,15,30,45]:
    q=h.copy()
    q.loc[q.delay>n,['first','later','y']]=0
    for t in ['first','later','y']:c.contrast(q,'horizon'+str(n),q.n==1,q.n==7,keys,t)
for k in [1,2,3,4]:
    g=h[h.switches==k]
    test(g,'moves'+str(k))
test(h.assign(moves=h.switches.clip(upper=6)),'movesMatch',key=keys+['moves'])
for t in [60,120,240]:
    c.L=t;g=c.build(t);g['later']=g.y-g['first'];test(g,'lag'+str(t))
save('sensitivity')
