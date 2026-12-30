import numpy as np,pandas as pd
m=pd.read_csv('metrics.csv')
assert np.allclose(m.raw-m.corrected,m.gain)
assert ((m.lower<=m.gain)&(m.gain<=m.upper)).all()
for _,g in m.groupby(['city','scenario']):
    a=g[g.format=='all'].iloc[0];v=g[g.format!='all']
    assert a.n==v.n.sum()
    for k in ['raw','corrected','helped','harmed','coverage']:
        assert np.isclose(a[k],np.average(v[k],weights=v.n))
a=m.query("format=='all' and scenario=='main'")
assert a.n.sum()==620419
x=pd.read_csv('extra.csv').query("scenario=='main'")
assert np.allclose(a.raw,x.raw) and np.allclose(a.corrected,x['median'])
assert (x.tv_posterior<x.tv_prior).all()
assert (x.tv_median>x.tv_raw).sum()==1
p=pd.read_csv('classification.csv')
assert np.allclose(p.raw-p.posterior,p.gain)
assert np.isclose(pd.read_csv('mixture.csv').estimated.sum(),1)
print('Verified sample sizes, weighted losses, probability and distribution checks')
