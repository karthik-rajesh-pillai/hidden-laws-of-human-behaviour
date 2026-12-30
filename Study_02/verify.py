import pandas as pd,numpy as np
s=pd.read_csv('scores.csv').set_index('model')
c=pd.read_csv('checks.csv').set_index('group')
t=pd.read_csv('travel.csv')
m=pd.read_csv('matched.csv').set_index('match')
assert np.isclose(s.loc['frequency','bits']-s.loc['history','bits'],c.loc['all','gain'])
assert np.allclose(c.return_gain,c.gain*c.return_share)
assert c.loc[['2016','2017','2018','2019'],'events'].sum()==566332
assert (s.accuracy.between(0,1)).all() and len(t)==48
for _,g in t.groupby(['period','weighted','position']):
    assert len(g)==4
    assert g[g.travel=='all'].events.iloc[0]==g[g.travel!='all'].events.sum()
z=t.query('period=="all" and not weighted and not position').set_index('travel')
assert np.isclose(z.loc['none','diff'],m.loc['no_travel_before_forecast','difference'])
assert np.isclose(z.loc['all','diff'],m.loc['hour_duration','difference'])
print('Score, sample, decomposition and matching checks passed.')
