import pandas as pd
import numpy as np
e=pd.read_csv('effects.csv').set_index(['test','kind'])
assert e.index.is_unique
assert np.allclose((e.observed-e.reference).dropna(),e.loc[e.observed.notna(),'delta'])
assert (e.low<=e.high).all()
r=e.loc[('main','SNS'),:]
assert r.events==198 and r.students==132 and np.isclose(r.observed,125/198)
assert np.isclose(r.delta,0.11881021615870102)
for k in ['SNS','switch']:
    a,b=[e.loc[(t,k),:] for t in ['fixed','check_middle']]
    assert a.events==b.events and a.observed==b.observed
for t in ['fixed','check_middle']:
    assert np.isclose(e.loc[(t,'SNS'),'delta']-e.loc[(t,'switch'),'delta'],e.loc[(t,'SNS-switch'),'delta'])
assert e.loc[('fixed','switch'),'delta']<0<e.loc[('check_middle','switch'),'delta']
print('Checks passed')
