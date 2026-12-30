# Run after primary specifications. All extensions are exploratory.
from sklearn.model_selection import GroupKFold
from scipy.stats import false_discovery_control
items=['disappoint','obligation','feel_bad','prove','importance','understand','interest','enjoyment']
for j,k in enumerate(items,1):
    u=a[f'SM04_0{j}']
    a[k]=u.where(u.between(1,7))
assert a[items].notna().all().all()
result.clear()
within(a,'eight','y1',ratings=items)
within(a,'importance only','y1',ratings=['importance','obligation'])
within(a[a.week==0],'first block','y1',ratings=items)
within(a[a.week==1],'second block','y1',ratings=items)
within(a,'same day eight','y1','dayid',ratings=items)
within(a[a.DS02_01==0],'without class','y1',ratings=items)
# Only retain origins immediately following an observed prompt or first prompt of day.
valid_prev=(d.groupby('dayid').beep.diff()==1)&d.groupby('dayid').ok.shift().eq(True)
within(a.loc[(valid_prev|d.beep.eq(1)).loc[a.index]],'known start','y1')
extra=pd.DataFrame(result,columns=est.columns)
se=(extra.high-extra.coefficient)/t.ppf(.975,extra.people-1)
extra['p']=2*t.sf(abs(extra.coefficient/se),extra.people-1)
idx=extra.analysis.eq('eight')
pv=extra.loc[idx,'p'].to_numpy();order=np.argsort(pv)
extra.loc[idx,'holm_p']=np.clip(np.maximum.accumulate(pv[order]*np.arange(8,0,-1))[np.argsort(order)],0,1)
extra.to_csv('exploratory.csv',index=False)
print(extra[idx|extra.item.eq('importance')].round(5).to_string(index=False))
# Additional forecasting checks on identical rows.
print('Always-study accuracy',a.loc[te,'y1'].mean())
cv=[]
for split in ['time','new people']:
    forecasts={}
    for name,cols in [('context',[]),('interest and obligation',mot),('importance',['importance']),('eight',items)]:
        if split=='time':pr=forecast(cols);sel=te
        else:
            Z=pd.concat([X,a[cols]],axis=1);sel=np.ones(len(a),bool);pr=np.zeros(len(a))
            for left,right in GroupKFold(5).split(Z,groups=a.id):
                assert not set(a.id.iloc[left])&set(a.id.iloc[right])
                lm=LogisticRegression(C=1,max_iter=1500,tol=1e-9).fit(Z.iloc[left],a.y1.iloc[left])
                pr[right]=lm.predict_proba(Z.iloc[right])[:,1]
        y=a.y1[sel].to_numpy()
        losses=-np.log2(np.where(y,pr,1-pr))
        forecasts[name]=losses
        gap=forecasts['context']-losses
        z=pd.DataFrame(dict(gap=gap,n=1),index=a.id[sel]).groupby(level=0).sum().to_numpy()
        rng=np.random.default_rng(208)
        bs=z[rng.integers(len(z),size=(3000,len(z)))].sum(1)
        cv.append([split,name,len(y),len(z),losses.mean(),((pr>=.5)==y).mean(),gap.mean(),*np.quantile(bs[:,0]/bs[:,1],[.025,.975])])
comp=pd.DataFrame(cv,columns='split model rows people bits accuracy gain low high'.split())
comp.to_csv('extra_forecasts.csv',index=False)
print(comp.round(5).to_string(index=False))
assert np.isclose(comp.iloc[1].gain,f.iloc[-1].gain)
print('rates',a.groupby(a.interest.ge(5)).y1.mean().to_dict(),a.groupby(a.obligation.ge(5)).y1.mean().to_dict())
# Require overlap on at least one named task, excluding "other".
nms=tasks[:6]
result.clear();rates=[]
for j,src in [(1,a),(2,b)]:
    follow=d.groupby('dayid')[nms].shift(-j).loc[src.index]
    valid=src[nms].sum(axis=1)>0
    valid&=src['y'+str(j)].eq(0)|follow.notna().all(axis=1)
    subset=src.loc[valid].copy()
    subset['same']=((subset[nms]==1)&follow.loc[valid].eq(1)).any(axis=1).astype(float)
    assert (subset.same<=subset['y'+str(j)]).all()
    rates.append([j,len(subset),subset.id.nunique(),int(subset.same.sum()),subset.same.mean()])
    within(subset,'overlap '+str(j),'same')
pd.DataFrame(rates,columns='horizon n students matches rate'.split()).to_csv('tasks.csv',index=False)
pd.DataFrame(result,columns=est.columns).to_csv('task_effects.csv',index=False)
print(rates,result)
prev=a.y1[tr].mean(); yt=a.y1[te]
print('Training prevalence, constant loss, coverage',prev,-np.mean(yt*np.log2(prev)+(1-yt)*np.log2(1-prev)),len(a)/len(base))
