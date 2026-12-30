import numpy as np,pandas as pd
c=pd.read_csv('counts.csv')
p=pd.read_csv('paths.csv')
e=pd.read_csv('effects.csv')
assert c.events.sum()==1827147 and c.events.iloc[-2:].sum()==155859
assert np.allclose(c.move*c.given_move,c['first'])
for x in (p,e):
    assert np.allclose(x.high-x.low,x['diff'])
    assert (x.lower<=x['diff']).all() and (x.upper>=x['diff']).all()
for name,h in p.groupby('test'):
    assert h.events.nunique()==h.cells.nunique()==h.people.nunique()==1
    h=h.set_index('outcome')
    for col in ['low','high','diff']:
        assert np.isclose(h.loc['first',col]+h.loc['later',col],h.loc['y',col])
    if name in ['forward_seven','forward_many','forward_age']:
        r=e[(e.lag==180)&(e.test==dict(forward_seven='seven',forward_many='balanced',forward_age='age')[name])].iloc[0]
        assert np.isclose(r['diff'],h.loc['y','diff'])
assert (p.loc[p.test=='forward_seven','events']==414061).all()
print('Verified counts, component sums, bounds and repeated estimates')
