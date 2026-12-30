import pandas as pd
import numpy as np
m=pd.read_csv('models.csv')
d=pd.read_csv('parts.csv')
e=pd.read_csv('effects.csv')
f=pd.read_csv('initial_models.csv')
pd.testing.assert_frame_equal(m[m.model!='return_only'].reset_index(drop=True),f)
for version in ['original','merged']:
    v=m[(m.coding==version)&(m.weights=='weighted')].set_index('model')
    t=e[e.coding==version].set_index('group')
    for _,row in d[d.coding==version].iterrows():
        assert np.isclose(row.return_decision+row.other_choice,t.loc[row.year,'gain'])
    assert np.isclose(v.loc['duration','bits']-v.loc['history','bits'],t.loc['all','gain'])
    assert t.loc[['2016','2017','2018','2019'],'events'].sum()==t.loc['all','events']
    assert t.loc['all','low']<t.loc['all','gain']<t.loc['all','high']
print('Passed initial-run, outcome decomposition, count and interval checks.')
