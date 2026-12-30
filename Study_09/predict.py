from pooled import np,pd,build
from sklearn.ensemble import HistGradientBoostingClassifier
import pooled as c
g=build(180)
c.L=180
q=g[(g.year<=2019)&g.n.isin([1,7])].copy()
q['later']=q.y-q['first']
for minute in [59,60]:
    h=q.copy();h.loc[h.delay>minute,['first','later','y']]=0
    for t in ['first','later','y']:c.contrast(h,'minute'+str(minute),h.n==1,h.n==7,['origin','current','hour','weekend'],t)
pd.DataFrame(c.rows,columns='lag test outcome events diaries cells one many difference lower upper'.split()).to_csv('oldtiming.csv',index=False)
# Three outcomes, mutually exclusive. All eligible counts included.
rng=np.random.default_rng(931)
train=g[(g.year<=2019)].sample(n=400000,random_state=931)
test=g[g.year>=2021].copy()
def target(d):return np.where(d['first']==1,1,np.where(d.y==1,2,0))
y=target(test);w=test.w.values;out=[];pred={}
base=['origin','current','hour','weekend','duration']
for name,cols in [('context',base),('age',base+['age']),('count',base+['age','n'])]:
    model=HistGradientBoostingClassifier(categorical_features=[0,1],max_iter=60,max_leaf_nodes=15,min_samples_leaf=150,l2_regularization=2,early_stopping=False,random_state=931)
    model.fit(train[cols],target(train),sample_weight=train.w/train.w.mean())
    p=model.predict_proba(test[cols]);pred[name]=p
    print(name,np.average(-np.log(p[np.arange(len(y)),y]),weights=w),flush=True)
for name,mask in [('all',np.ones(len(y),bool)),('multiple',test.n.values>1),('oneOrSeven',test.n.isin([1,7]).values)]:
    for method,p in pred.items():
        def loss(a):return -np.log(a[np.arange(len(y)),y])
        b=pred['age'];delta=loss(b)-loss(p)
        gain=np.average(delta[mask],weights=w[mask])
        score=pd.Series((w*(delta-gain))[mask]).groupby(test.id.values[mask]).sum()
        se=np.linalg.norm(score)/w[mask].sum()
        def avg(v):return np.average(v[mask],weights=w[mask])
        out.append([name,method,mask.sum(),avg(loss(p)),gain,gain-1.96*se,gain+1.96*se,avg((p[:,0]-(y==0))**2),avg(1-p[:,0]),avg(y>0)])
pd.DataFrame(out,columns='group model n loss gain low high brier predicted actual'.split()).to_csv('prediction.csv',index=False)
