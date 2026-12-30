import pandas as pd,numpy as np
a=pd.read_csv('contrasts.csv')
assert np.allclose(a.stop-a.duration,a['diff'])
assert ((a.low<a['diff'])&(a.high>a['diff'])).all()
for k,g in a.groupby(['period','match']):
    assert g.n.nunique()==1
    if k[1]=='aligned':assert g.duration.nunique()==g.stop.nunique()==1
    else:assert g.stop.sum()<=1.000001 and g.duration.sum()<=1.000001
v=a.query("match=='same' and period=='recent' and outcome=='clock'").iloc[0]
assert (v.n,v.diaries)==(48450,11894)
r=pd.read_csv('chains.csv')
assert np.allclose(r.all_duration_share+r.any_stop_share,1)
assert (r.single_duration+r.multi_duration==r.all_duration_n).all()
c=r.query("origins=='off5' and lag==240").iloc[0]
assert (c.returns,c.single,c.single_duration,c.multi_duration)==(259,102,100,155)
d=pd.read_csv('decomposition.csv')
for _,g in d.groupby(['group','baseline']):
    g=g.set_index('component')
    for k in ['minute240','mean_reference','difference']:
        assert np.isclose(g.loc['any',k],g.loc['single',k]+g.loc['multiple',k])
assert np.isclose(d.iloc[1].minute240,c.multi_rate)
print('Checks passed')
