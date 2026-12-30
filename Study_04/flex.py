def module(part,digest):
    path=Path(part+'.zip')
    if not path.exists():urlretrieve('https://www.bls.gov/tus/datafiles/'+part+'-1718.zip',path)
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
    with ZipFile(path) as z:
        name,=[k for k in z.namelist() if k.lower().endswith('.dat')]
        with z.open(name) as stream:
            a=pd.read_csv(stream);a.columns=a.columns.str.upper()
            assert a[K].is_unique
            return a.set_index(K)
lv=module('lvresp','88f653a69989e981bd98e9b937dd6a121497918d34c13bacf08520bae05aa622')
rw=module('lvwgts','2732a84a9508fba4651b8faab7163ec7df61c1cc82b184780ade1981c023bd10')
d=pd.DataFrame(dict(id=v[K].to_numpy(),loss=err,acc=hit,n=1)).groupby('id').sum()
a=lv.join(d,how='inner').join(r[['TUDIARYDAY','TRHOLIDAY','TUYEAR']])
print('Total, matched',len(lv),len(a),flush=True)
assert a.TUYEAR.isin([2017,2018]).all()
W=np.c_[a.LUFINLWGT,rw.loc[a.index,['LUFINLWGT%03d'%j for j in range(1,161)]]]
assert np.isfinite(W).all()
def estimate(g):
    weights=W[g]
    mat=weights.T@a.loc[g,['n','loss','acc']].to_numpy()
    return mat[:,1:]/mat[:,0,None]
out=[]
def contrast(label,g1,g2):
    assert not (g1&g2).any()
    l1,l2=estimate(g1),estimate(g2)
    diff=l1-l2
    se=np.sqrt(4/160*((diff[1:]-diff[0])**2).sum(0))
    for k,metric in enumerate(['bits','accuracy']):
        x=diff[0,k]
        out.append([label,metric,g1.sum(),g2.sum(),a.n[g1].sum(),a.n[g2].sum(),l1[0,k],l2[0,k],x,x-1.96*se[k],x+1.96*se[k]])
yes=a.LEJF_1==1;no=a.LEJF_1==2;wd=~a.TUDIARYDAY.isin([1,7])&(a.TRHOLIDAY==0);we=a.TUDIARYDAY.isin([1,7])&(a.TRHOLIDAY==0)
for label,g in [('all',a.n>0),('weekday',wd),('weekend',we),('2017',a.TUYEAR==2017),('2018',a.TUYEAR==2018)]:
    contrast(label,yes&g,no&g)
contrast('frequent vs employer weekday',yes&(a.LEJF_1A==1)&wd,no&(a.LEJF_3==2)&wd)
contrast('frequent vs rarely weekday',yes&(a.LEJF_1A==1)&wd,yes&(a.LEJF_1A==3)&wd)
tab=pd.DataFrame(out,columns='group metric diaries1 diaries2 events1 events2 first second diff low high'.split())
tab.to_csv('flexibility.csv',index=False);print(tab.round(5).to_string(index=False))
# Additional sensitivity check after seeing the crude contrasts.
a=a.join(r[['TRDTOCC1','TRDPFTPT','TROHHCHILD']]);a['weekend']=a.TUDIARYDAY.isin([1,7])
def balanced(label,sel,keys):
    # Common occupation strata. Recompute weights, means and overlap in each replicate.
    mask=sel&(yes|no)&(a.TRDTOCC1>0)&(a.TRDPFTPT>0)&(a.TROHHCHILD>0)
    us=a.loc[mask]
    j=us.groupby(keys).ngroup().to_numpy()
    group=yes[mask].to_numpy()
    both=np.intersect1d(j[group],j[~group])
    keep=np.isin(j,both);j=j[keep];group=group[keep]
    obs=us.loc[keep]
    wts=W[mask][keep];losses=obs.loss.to_numpy();sizes=obs.n.to_numpy()
    def est(w):
        mass=[];meanloss=[]
        for g in [group,~group]:
            mass.append(np.bincount(j[g],weights=w[g]*sizes[g],minlength=j.max()+1)[both])
            meanloss.append(np.bincount(j[g],weights=w[g]*losses[g],minlength=j.max()+1)[both]/mass[-1])
        return np.average(meanloss[0]-meanloss[1],weights=2/(1/mass[0]+1/mass[1]))
    y=np.array([est(w) for w in wts.T])
    se=np.sqrt(4/160*np.sum((y[1:]-y[0])**2))
    raw=sum(sign*np.average(losses[g]/sizes[g],weights=wts[g,0]*sizes[g]) for sign,g in [(1,group),(-1,~group)])
    return [label,len(obs),len(both),raw,y[0],y[0]-1.96*se,y[0]+1.96*se]
keys=['TRDTOCC1','TRDPFTPT','TROHHCHILD']
stats=[balanced('occupation',a.n>0,keys[:1]),balanced('full',a.n>0,keys+['weekend']),balanced('weekday',wd,keys),balanced('weekend',we,keys)]
res=pd.DataFrame(stats,columns='adjustment diaries strata same_sample_raw diff low high'.split())
assert np.isfinite(res['diff']).all()
res.to_csv('adjusted.csv',index=False);print(res.to_string(index=False))
