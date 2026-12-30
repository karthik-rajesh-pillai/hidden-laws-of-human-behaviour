import pandas as pd
import numpy as np
l=pd.read_csv('lags.csv')
assert np.allclose(l.observed-l.expected,l.excess)
m=pd.read_csv('middle.csv')
assert np.allclose(m.study*m.conditional,m.overall)
assert list(np.rint(m.n*m.overall))==[128,865,84,30]
z=pd.read_csv('checks.csv')
u=z[z.type=='aligned']
assert list(u.events)==[807,252,59]
assert np.isclose(u.estimate.iloc[0]-u.estimate.iloc[1],.08466884607462587)
p=pd.read_csv('forecast.csv').set_index('group')
assert p.loc['all','labels']==1570*6
assert np.allclose(p.baseline-p.extended,p.gain)
for col in ['baseline','extended','gain']:
    g=p.loc[['absent','present']]
    assert np.isclose(np.average(g[col],weights=g.labels),p.loc['all',col])
t=pd.read_csv('transfer.csv')
assert np.allclose(t.base-t.loss,t.gain)
print('Verified')
