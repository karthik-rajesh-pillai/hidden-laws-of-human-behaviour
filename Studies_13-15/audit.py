"""Post hoc tests. Preserve the original evaluation and add historical baselines."""
import study as s
from study import np,pd
s.w=20
def extra(tag):
    d=s.load(tag)
    b=s.feats(d,20,tag)
    # First eligible target after 20 visits. Count through current only.
    age=d.groupby('u').cumcount().values
    prev=d.assign(pos=np.arange(len(d))).groupby(['u','v']).pos.diff().fillna(1e7).values
    fresh=(prev>20)&(age>=20)
    running=pd.Series(fresh.astype(int)).groupby(d.u).cumsum().values
    sel=(age>=39)&(d.u.values==np.roll(d.u.values,-1));sel[-1]=False
    b['lifetime']=(running[sel]+5)/(age[sel]-19+10)
    b['delta']=b.freq-b.lifetime
    # No future response used in this fixed reference
    b['frozen']=b.loc[b.test].groupby('user').lifetime.transform('first')
    return b
def ranks(y,p,u,name):
    n=np.bincount(u);a=np.bincount(u,weights=y);den=a*(n-a)
    ranks=pd.Series(p).groupby(u).rank().to_numpy()
    win=np.bincount(u,weights=y*ranks)-a*(a+1)/2
    # Reproduce full AUC and remove all pairs with forecast indices at most 40 apart
    close=np.zeros_like(den);hits=np.zeros_like(den)
    for k in range(1,41):
        sel=(u[k:]==u[:-k])&(y[k:]!=y[:-k])
        ii=u[k:][sel]
        diff=(p[k:][sel]-p[:-k][sel])*(y[k:][sel]-y[:-k][sel])
        close+=np.bincount(ii,minlength=len(n))
        hits+=np.bincount(ii,weights=(np.sign(diff)+1)/2,minlength=len(n))
    common=(n>=100)&(close>0)&(den>close)
    diff=(win[common]-hits[common])/(den[common]-close[common])-hits[common]/close[common]
    se=diff.std(ddof=1)/np.sqrt(len(diff))
    differences.append([tag,name,len(diff),diff.mean(),diff.mean()-1.96*se,diff.mean()+1.96*se])
    for label,h,z in [('all',win,den),('near',hits,close),('far',win-hits,den-close)]:
        for minimum in [1,100]:
            ok=(z>0)&(n>=minimum)
            v=h[ok]/z[ok];m=v.mean();se=v.std(ddof=1)/np.sqrt(len(v))
            assert min(v)>=-1e-7 and max(v)<1.000001
            out.append([tag,name,label,minimum,len(v),m,m-1.96*se,m+1.96*se,h[ok].sum()/z[ok].sum()])
out=[];bench=[];null=[];differences=[]
b=extra('NYC');train=b[b.train]
def trees(cols):
    return s.HistGradientBoostingClassifier(max_iter=70,max_leaf_nodes=15,min_samples_leaf=150,random_state=153,early_stopping=False).fit(train[cols],train.y)
base=trees(s.X);expanded=trees(s.X+['lifetime','delta'])
simple=s.LogisticRegression(max_iter=500).fit(train[['freq']],train.y)
for tag in ['NYC','TKY','Gowalla']:
    if tag!='NYC':b=extra(tag)
    te=b[b.test];u=pd.factorize(te.user)[0];y=te.y.values
    pred={'history':simple.predict_proba(te[['freq']])[:,1],'tree':base.predict_proba(te[s.X])[:,1],'extended':expanded.predict_proba(te[s.X+['lifetime','delta']])[:,1],'personal':te.lifetime.values,'fixed':te.frozen.values}
    for k,p in pred.items():
        if k!='fixed':ranks(y,p,u,k)
        loss=s.logloss(y,p)
        bench.append([tag,k,loss.mean(),s.roc_auc_score(y,p),*s.interval(s.logloss(y,pred['personal'])-loss,u),*s.interval(s.logloss(y,pred['fixed'])-loss,u)])
    # iid diagnostic. Generate each user's outcomes independently with frozen rate.
    # Add 20 warm-up draws per user. Construct conventional rolling score.
    rng=np.random.default_rng(938)
    start=np.r_[0,np.flatnonzero(np.diff(u))+1]
    n=np.bincount(u);rates=pred['fixed'][start]
    pr=np.repeat(rates,n+20);idx=np.arange(len(u))+(u+1)*20
    for j in range(30):
        zz=(rng.random(len(pr))<pr).astype(int)
        cs=np.r_[0,np.cumsum(zz)]
        v=(cs[idx]-cs[idx-20])/20
        null.append([tag,j,*s.within(zz[idx],v,u)])
        if j==0:ranks(zz[idx],v,u,'iid_demo')
    print(tag,flush=True)
pd.DataFrame(out,columns='cohort model pairs minimum users mean low high pair_weighted'.split()).to_csv('within.csv',index=False)
pd.DataFrame(bench,columns='cohort model loss auc vs_personal low high vs_fixed low_fixed high_fixed'.split()).to_csv('benchmark.csv',index=False)
pd.DataFrame(null,columns='cohort draw auc users'.split()).to_csv('null.csv',index=False)

pd.DataFrame(differences,columns='cohort model users gain low high'.split()).to_csv('spacing.csv',index=False)
