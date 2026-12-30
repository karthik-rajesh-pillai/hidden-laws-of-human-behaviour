import core as c
from core import pd,np
keys=['origin','current','hour','weekend']
out=[]
for L in [175,179,180,181,185]:
    c.L=L
    g=c.build(L)
    h=g[g.n.isin([1,7])].copy()
    h['later']=h.y-h['first']
    for v in ['first','later','y']:
        c.contrast(h,'landmark',h.n==1,h.n==7,keys,v)
    if L!=180:continue
    for minute in [1,5,10,15,20,25,30,35,40,45,50,55,59,60]:
        q=h.copy()
        q.loc[q.delay>minute,['first','later','y']]=0
        for t in ['first','later','y']:c.contrast(q,'minute'+str(minute),q.n==1,q.n==7,keys,t)
    for t in ['first','later','y']:
        q=h.copy();q.loc[q.delay!=60,t]=0
        c.contrast(q,'exact60',q.n==1,q.n==7,keys,t)
    h['next']=h.switches.ge(2).astype(float)
    c.contrast(h,'twoOrMore',h.n==1,h.n==7,keys,'next')
    # Matched weighted rate decomposition by opportunity
    mass=h.groupby(keys+['n']).w.sum().unstack().dropna()
    mass['q']=mass[1]*mass[7]/(mass[1]+mass[7]);mass.q/=mass.q.sum()
    z=h.join(mass,on=keys,how='inner')
    z['weight']=z.w*z.q/np.where(z.n==1,z[1],z[7])
    for n,d in z.groupby('n'):
        for category in ['first','later']:
            op=d.move if category=='first' else d.next
            P=(d.weight*op).sum();Y=(d.weight*d[category]).sum()
            out.append([n,category,P,Y/P,Y])
    v=z.groupby(keys+['n']).weight.sum().unstack()
    assert np.allclose(v[1],v[7]) and np.isclose(v[1].sum(),1)
    for col in ['first','later','y']:
        z[col]=z.weight*z[col]*np.where(z.n==7,1,-1)
    z.groupby('origin')[['weight','first','later','y']].sum().to_csv('contributions.csv')
pd.DataFrame(out,columns='n route opportunity conditional rate'.split()).to_csv('opportunities.csv',index=False)
pd.DataFrame(c.rows,columns='lag test outcome events diaries cells one many difference lower upper'.split()).to_csv('timing.csv',index=False)
