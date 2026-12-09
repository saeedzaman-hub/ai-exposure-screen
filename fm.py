import pandas as pd, numpy as np, statsmodels.api as sm, sys, json
R=pd.read_pickle('R.pkl'); M=pd.read_pickle('M.pkl')
BASK=['NVDA','AVGO','AMD','MU','ANET','MRVL']; NONMEM=['STRL','CRDO','TLN']
B=R[BASK].mean(axis=1); S=R['SPY']; Q=R['QQQ']
SECT=None
try:
    SECT=pd.read_pickle('sector.pkl')  # tk -> ggroup
except Exception: pass
stocks=[c for c in R.columns if c not in BASK+['SPY','QQQ']+NONMEM]
ends=[pd.Timestamp(x) for x in ['2023-12-29','2024-12-31','2025-12-31','2026-06-30']]
def loadings(end, cols, win=250):
    idx=R.index[R.index<=end][-win:]
    X=np.column_stack([np.ones(len(idx)),S[idx],B[idx]])
    out={}
    for c in cols:
        y=R.loc[idx,c]; m=y.notna()
        if m.sum()<200: continue
        yy=y[m].values; Xm=X[m.values]
        g=np.linalg.lstsq(Xm,yy,rcond=None)[0]
        xb=np.column_stack([np.ones(m.sum()),S[idx][m]]); bm=np.linalg.lstsq(xb,yy,rcond=None)[0]
        res=yy-xb@bm
        xq=np.column_stack([np.ones(m.sum()),Q[idx][m]]); bq=np.linalg.lstsq(xq,yy,rcond=None)[0]
        out[c]=dict(gamma=g[2],beta=bm[1],qbeta=bq[1],ivol=res.std(),rawai=np.polyfit(B[idx][m],yy,1)[0])
    return pd.DataFrame(out).T
L={e:loadings(e,stocks+NONMEM) for e in ends}
if __name__=='__main__':
    bb=np.polyfit(S['2023':'2026'],B['2023':'2026'],1)[0]; print('basket beta to SPY 2023-26:',round(bb,2))
A=(B-1.6*S)
def days(kind, k=1.6, cut=-0.035):
    rng=(R.index>='2024-01-01')
    if kind=='ai': m=((B-k*S)<=cut)&rng
    else: m=(S<=-0.015)&((B-k*S).abs()<=0.01)&rng
    return list(R.index[m])
def build(d, use_raw=False, excl=()):
    e=max(x for x in ends if x<d); l=L[e].loc[[c for c in L[e].index if c in stocks and c not in excl]]
    pos=R.index.get_loc(d)
    mom=(1+R.iloc[pos-252:pos-21][l.index]).prod()-1
    mc=np.log(M.iloc[pos-1][l.index])
    ar=(R.loc[d,l.index]-l.beta*S[d])*100
    df=pd.DataFrame(dict(ar=ar,ai=l.rawai if use_raw else l.gamma,beta=l.beta,qbeta=l.qbeta,ivol=l.ivol,mom=mom,lmc=mc)).dropna(subset=['ar','ai','beta'])
    df['lmc']=df.lmc.fillna(df.lmc.median()); df['mom']=df.mom.fillna(df.mom.median())
    lo,hi=df.ar.quantile([.01,.99]); df['ar']=df.ar.clip(lo,hi)
    return df
X=['ai','beta','qbeta','ivol','mom','lmc']
def cs(df, xs=X, sector=True):
    Z=(df[xs]-df[xs].mean())/df[xs].std()
    if sector and SECT is not None:
        dm=pd.get_dummies(df.index.map(SECT).fillna('NA'),drop_first=True,dtype=float); dm.index=df.index; Z=pd.concat([Z,dm],axis=1)
    r=sm.OLS(df.ar,sm.add_constant(Z)).fit()
    return r
def fmrun(dlist, **kw):
    co=[];ts=[]
    for d in dlist:
        df=build(d,**{k:v for k,v in kw.items() if k in('use_raw','excl')})
        r=cs(df,sector=kw.get('sector',True)); co.append(r.params[X]); ts.append(r.tvalues['ai'])
    C=pd.DataFrame(co,index=dlist); n=len(C)
    out=pd.DataFrame({'coef':C.mean(),'t':C.mean()/(C.std()/np.sqrt(n))})
    return out, C, np.array(ts)
if __name__=='__main__':
    ai=days('ai'); pl=days('placebo'); print('AI days',len(ai),'placebo',len(pl))
    print([str(x.date()) for x in ai])
    for nm,dl in [('AI',ai),('Placebo',pl)]:
        o,C,ts=fmrun(dl); print(nm,'\n',o.round(2).to_string(),'\n neg share',round((C.ai<0).mean(),2),'days t<-1.96',(ts<-1.96).sum())
