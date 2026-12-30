import pandas as pd, numpy as np
p=pd.read_csv('within.csv')
r=pd.read_csv('raw_rates.csv')
u=pd.read_csv('tasks.csv')
m=pd.read_csv('forecast.csv')
x=pd.read_csv('exploratory.csv').query('analysis=="eight"')
a=pd.read_csv('extra_forecasts.csv')
pd.testing.assert_frame_equal(m,pd.read_csv('initial.csv'))
for k,n,y in [('next',4038,3051),('break',533,221)]:
    s=r[r.target==k]
    assert s.n.sum()==n and np.isclose((s.n*s.rate).sum(),y)
assert np.allclose(u.matches/u.n,u.rate)
assert np.allclose(m.bits.iloc[0]-m.bits,m.gain)
assert len(x)==8 and x.holm_p.between(0,1).all()
assert np.allclose(p.low+p.high,2*p.coefficient)
for k,g in a.groupby('split'):
    assert g.people.nunique()==1 and np.allclose(g.bits.iloc[0]-g.bits,g.gain)
assert a.query('split=="new people"').people.iloc[0]==298
print('Checked first run, sample counts, task overlaps, model comparisons and intervals.')
