def match(f,keys,tag,model):
    z=f.copy()
    z['we']=z.w*z.err;z['wh']=z.w*z.hit
    group=keys+['side']
    cells=z.groupby(group).agg(W=('w','sum'),L=('we','sum'),H=('wh','sum'))
    paired=cells.W.unstack().dropna()
    h=2/(1/paired[0]+1/paired[1])
    cells=cells.join((h/h.sum()).rename('share'),on=keys).dropna()
    z=z.join(cells,on=group).dropna()
    coef=(2*z.side-1)*z.share*z.w/z.W
    assert np.isclose(coef.sum(),0) and np.isclose(abs(coef).sum(),2)
    def test(y,mu):
        point=(coef*y).sum()
        residual=(coef*(y-mu)).groupby(z.id).sum()
        se=np.sqrt((residual**2).sum())
        return [point,point-1.96*se,point+1.96*se]
    return [tag,model,len(f),len(z),z.id.nunique(),len(h),
            np.average(z.err[z.side==1],weights=z.w[z.side==1])-np.average(z.err[z.side==0],weights=z.w[z.side==0]),
            *test(z.err,z.L/z.W),*test(z.hit,z.H/z.W)]
rows=[]
for tag,mask in [('employed',E),('retired',R),('unemployed',U),('all',i>=0)]:
    z=ctx[mask&~H]
    for name,keys in [('hour and activity',['hour','cur']),('add setting and duration',['hour','cur','setting','duration']),('add year and prior',['hour','cur','setting','duration','year','prior'])]:
        rows.append(match(z,keys,tag,name))
    for name,sub in [('home',z[z.setting==1]),('work activity',z[z.cur==4]),('exclude work and travel',z[(z.cur!=4)&(z.cur!=16)&(z.prior!=4)&(z.prior!=16)])]:
        if tag=='employed':rows.append(match(sub,['hour','cur','setting','duration'],tag,name))
m=pd.DataFrame(rows,columns='group context eligible retained diaries strata raw_same_rows bits low high accuracy acc_low acc_high'.split())
m.to_csv('overlap.csv',index=False);print(m.round(5).to_string(index=False))
