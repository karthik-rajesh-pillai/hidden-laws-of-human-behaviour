import pandas as pd,numpy as np
r=pd.read_csv('ratios.csv')
p=pd.read_csv('profiles.csv')
assert np.allclose(p.groupby(['source','part']).share.sum(),1)
for (src,part),g in p.groupby(['source','part']):
    a=g.set_index('minute').share
    v=r.query("source==@src and part==@part and centre=='quarter' and metric=='local'").iloc[0]
    assert np.isclose(v.share,a[a.index%15==0].sum())
    assert np.isclose(v.ratio,v.share*4/a[(a.index%15).isin([1,2,13,14])].sum())
e=pd.read_csv('elapsed.csv')
for name in ['eligible','returns']:
    m=e.pivot(index='lag',columns='group',values=name)
    assert (m['on']+m['off']==m['all']).all()
    assert (m.off5<=m.off).all()
assert m.loc[240,'off5']==259
for v in pd.read_csv('lags.csv').itertuples():
    h=e[e.group==v.group].set_index('lag').rate
    assert np.isclose(h[240]/h.loc[list(map(int,v.baseline.split()))].mean(),v.ratio)
print('All profiles, primary ratios, group counts and lag comparisons verified.')
