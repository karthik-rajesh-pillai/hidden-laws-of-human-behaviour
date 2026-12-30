import numpy as np, pandas as pd
g=pd.read_csv('groups.csv').set_index('group')
f=pd.read_csv('flexibility.csv')
pd.testing.assert_frame_equal(f,pd.read_csv('first_run.csv'))
z=pd.read_csv('comparisons.csv').set_index(['contrast','metric'])
assert g.loc['all','events']==566332 and g.loc['all','diaries']==39732
assert g.loc[['weekday','weekend','holiday'],'events'].sum()==566332
for name in ['E','U','R','child','alone']:
    for col in ['bits','accuracy','order_gain','diary_bits']:
        np.testing.assert_allclose(g.loc[name+' weekend',col]-g.loc[name+' weekday',col],z.loc[(name+' weekend gap',col),'estimate'])
assert f.iloc[0].diaries1+f.iloc[0].diaries2==10067
np.testing.assert_allclose(f['first']-f['second'],f['diff'])
for name in ['overlap','blind_overlap']:
    m=pd.read_csv(name+'.csv')
    assert (m.retained<=m.eligible).all()
    assert (m.low<m.bits).all() and (m.bits<m.high).all()
a=pd.read_csv('adjusted.csv')
assert (a.diaries<=10067).all() and (a.low<a['diff']).all() and (a['diff']<a.high).all()
assert np.isclose(g.loc['all','bits'],pd.read_csv('reference.csv').iloc[-1].bits)
print('Prior model scores, group contrasts, module repeatability, and overlap checks passed.')
