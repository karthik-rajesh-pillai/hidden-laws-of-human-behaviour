import numpy as np, pandas as pd
from numpy.testing import assert_allclose
s=pd.read_csv('models.csv'); f=pd.read_csv('benchmark.csv')
c=pd.read_csv('contrasts.csv'); r=pd.read_csv('routes.csv'); z=pd.read_csv('support.csv')
assert len(s)==6 and s[['places','order']].drop_duplicates().shape[0]==6
assert_allclose(s.iloc[:2][['bits','accuracy']].values,f.iloc[1:][['bits','accuracy']].values,atol=1e-7)
p=c.pivot(index='group',columns='contrast',values='estimate')
assert_allclose(p.order0-p.order2,p.attenuation)
assert_allclose(p.return2,p.return_share*p.order2)
for l in range(3):
    a=s[s.places==l].bits.to_numpy()
    assert_allclose(a[0]-a[1],p.loc['all','order'+str(l)])
g=c[c.contrast=='order2'].set_index('group')
for subset in [['known settings','missing setting'],['current travel','previous travel','neither travel'],list(map(str,range(2016,2020)))]:
    assert g.loc[subset,'events'].sum()==g.loc['all','events']==566332
for name,t in r[r.group=='pair'].groupby('match'):
    assert_allclose(t[t.component=='total']['diff'].iloc[0],t[t.component!='total']['diff'].sum())
for name,t in z.groupby('group'):
    assert t.events.nunique()==t.diaries.nunique()==1
    assert_allclose(t[t.setting]['diff'],r[(r.match=='current type')&(r.group==name)&(r.component=='total')]['diff'])
assert_allclose(r.query('match=="original" and group=="pair" and component=="total"')['diff'],.19132183874860467)
print('Verified benchmark, forecast contrasts, sample partitions, components and matched support.')
