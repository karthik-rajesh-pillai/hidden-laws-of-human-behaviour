from pathlib import Path
import pandas as pd,numpy as np,hashlib
assert hashlib.sha256(Path('protocol.md').read_bytes()).hexdigest()==Path('protocol.sha256').read_text().split()[0]
def get(name):return pd.read_csv(name+'.csv')
for name in ['primary','sensitivity','oldtiming','timing']:
    q=get(name)
    assert np.allclose(q.many-q.one,q.difference)
    for _,r in q.groupby(['lag','test']):
        if len(r)<3:continue
        r=r.set_index('outcome')
        for col in ['one','many','difference']:assert np.isclose(r.loc['first',col]+r.loc['later',col],r.loc['y',col])
p=get('primary').set_index(['test','outcome'])
assert p.loc[('seven','first'),'upper']>0 and p.loc[('seven','later'),'lower']>0
assert p.loc[('seven','y'),'hi90']>.02
for r in get('design').query("test!='common'").itertuples():
    assert np.isclose(r.difference,p.loc[(r.test,r.outcome),'difference'])
h=get('historical').query("test=='forward_seven'").set_index('outcome')
for r in get('oldtiming').query("test=='minute60'").itertuples():assert np.isclose(r.difference,h.loc[r.outcome,'diff'])
a=get('opportunities');assert np.allclose(a.opportunity*a.conditional,a.rate)
for _,g in get('prediction').groupby('group'):
    assert np.allclose(g[g.model=='age'].loss.iloc[0]-g.loss,g.gain)
assert get('prediction').iloc[0].n==324037
print('All numerical and protocol checks passed.')
