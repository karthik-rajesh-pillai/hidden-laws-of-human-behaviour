"""Run after study.py and audit.py or verify the bundled aggregate snapshot."""
from pathlib import Path
import hashlib,numpy as np,pandas as pd
assert hashlib.sha256(Path('protocol.md').read_bytes()).hexdigest()==Path('protocol.sha256').read_text().split()[0]
s=pd.read_csv('scores.csv')
v=s.query("window==20 and model=='tree' and cohort!='heldNYC'")
assert v.n.sum()==662031 and len(v)==3 and (v.low>0).all()
for key,g in s.groupby(['window','cohort']):
    assert g.n.nunique()==1
    assert np.allclose(g.gain,g.loc[g.model=='history','loss'].iat[0]-g.loss)
    assert (g.low<=g.gain).all() and (g.high>=g.gain).all()
a=pd.read_csv('within.csv')
z=pd.read_csv('spacing.csv')
for row in z.itertuples():
    h=a[(a.cohort==row.cohort)&(a.model==row.model)&(a.minimum==100)].set_index('pairs')
    if row.model=='tree':
        assert (h.users==row.users).all()
        assert np.isclose(h.loc['far','mean']-h.loc['near','mean'],row.gain)
        assert row.low>0
g=pd.read_csv('groups.csv')
assert np.allclose(g.change*g.conditional,g.outside)
b=pd.read_csv('benchmark.csv')
for q in b.query("model=='tree'").itertuples():
    old=v[v.cohort==q.cohort].iloc[0]
    assert np.isclose(q.loss,old.loss) and np.isclose(q.auc,old.auc)
for key,g in pd.read_csv('calibration.csv').groupby(['cohort','model']):
    row=s[(s.cohort==key[0])&(s.model==key[1])&(s.window==20)].iloc[0]
    assert g.n.sum()==row.n and np.isclose(np.average(g.observed,weights=g.n),row.observed)
assert pd.read_csv('null.csv').groupby('cohort').size().eq(30).all()
print('Verified event counts, paired scores, two-stage products, simulation counts, calibration, matched users, and audit agreement.')
