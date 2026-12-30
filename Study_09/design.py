import pooled as c
from pooled import pd,np
w=c.read('wgts','TUCASEID '+' '.join('TUFNWGTP%03d'%i for i in range(1,161)),'fd1970cb6376c11ec4d645256f6c4a82c44e70423c8ed4bc5ea687737108c2d5').set_index(c.K)
f=c.build(180)
f['later']=f.y-f['first']
keys=['origin','current','hour','weekend']
out=[]
def calc(g,name,common=False):
    codes=g.groupby(keys,sort=False).ngroup().values
    arm=(g.n.values>1).astype(int)
    if common:arm+=2*(g.year.values>=2021)
    m=4 if common else 2
    ix=codes*m+arm
    jj=w.index.get_indexer(g.case)
    assert jj.min()>=0
    vals=w.values
    y=g[['first','later','move']].values.T.copy(order='C')
    def fit(weights):
        a=np.bincount(ix,weights,minlength=(codes.max()+1)*m).reshape(-1,m)
        ok=(a>0).all(1);a=a[ok]
        mass=1/(1/a).sum(1);mass/=mass.sum()
        rates=np.array([mass@(np.bincount(ix,weights*yy,minlength=(codes.max()+1)*m).reshape(-1,m)[ok]/a) for yy in y])
        rates=np.vstack((rates,rates[0]+rates[1]))
        delta=rates[:,1::2]-rates[:,::2]
        return np.c_[delta,delta[:,1]-delta[:,0]] if common else delta
    base=fit(g.w.values)
    reps=np.stack([fit(vals[jj,j]) for j in range(160)])
    assert np.isfinite(reps).all()
    se=np.sqrt(((reps-base)**2).sum(0)*4/160)
    for j,armname in enumerate(['old','new','change'] if common else ['new']):
        for k,v in enumerate(['first','later','move','y']):
            b=base[k,j];s=se[k,j]
            out.append([name,armname,v,b,s,b-1.96*s,b+1.96*s,b-1.644854*s,b+1.644854*s])
    print(name,base[:,0],flush=True)
h=f[f.year>=2021]
calc(h[h.n.isin([1,7])],'seven')
calc(h[(h.n==1)|(h.n>=7)],'7plus')
calc(f[f.n.isin([1,7])],'common',True)
pd.DataFrame(out,columns='test period outcome difference se lower upper lo90 hi90'.split()).to_csv('design.csv',index=False)
