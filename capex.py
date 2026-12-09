import pandas as pd, numpy as np, statsmodels.api as sm
R=pd.read_pickle('R.pkl'); BASK=['NVDA','AVGO','AMD','MU','ANET','MRVL']
B=R[BASK].mean(axis=1); S=R.SPY
q=pd.read_csv('raw/hyperscaler_fundq.csv',dtype={'gvkey':str})
q['dd']=pd.to_datetime(q.datadate); q['rdq']=pd.to_datetime(q.rdq)
q=q.sort_values(['tic','dd'])
q['capq']=q.capxy-q.groupby(['tic','fyearq']).capxy.shift().fillna(0)
q.loc[q.fqtr==1,'capq']=q.capxy
q['yoy']=q.groupby('tic').capq.pct_change(4)
q['accel']=q.yoy-q.groupby('tic').yoy.shift(1)       # change in yoy growth vs last quarter
q['surp']=q.capq/q.groupby('tic').capq.transform(lambda s: s.shift(1).rolling(4).mean())-1  # vs trailing 4q avg
ev=q[(q.rdq>='2022-01-01')].dropna(subset=['accel']).copy()
idx=R.index
def win(d):
    p=idx.searchsorted(d,side='right')   # first trading day after release date (after close)
    return idx[p:p+2]
# rolling basket beta (prior 250d)
def bbeta(d):
    w=idx[idx<d][-250:]; return np.polyfit(S[w],B[w],1)[0]
ev['w0']=ev.rdq.map(lambda d: win(d)[0] if len(win(d))==2 else pd.NaT)
ev=ev.dropna(subset=['w0'])
ev['bar']=[ (B[win(d)]-bbeta(d)*S[win(d)]).sum()*100 for d in ev.rdq]
ev['hyp_ar']=[ (R.loc[win(d),t]-S[win(d)]).sum()*100 for d,t in zip(ev.rdq,ev.tic)]
print(len(ev),'events'); print(ev[['tic','rdq','capq','yoy','accel','bar']].tail(12).round(2).to_string())
for x in ['accel','yoy']:
    d=ev.dropna(subset=[x]); X=sm.add_constant(d[[x]]*100)
    r=sm.OLS(d.bar,X).fit(cov_type='cluster',cov_kwds={'groups':d.w0.astype('int64')})
    print(x,'coef (basket % per 1pp)',round(r.params[x],3),'t',round(r.tvalues[x],2),'n',len(d))
    X2=sm.add_constant(pd.concat([d[[x]]*100,d[['hyp_ar']]],axis=1))
    r2=sm.OLS(d.bar,X2).fit(cov_type='cluster',cov_kwds={'groups':d.w0.astype('int64')})
    print('  + hyperscaler own move:',round(r2.params[x],3),'t',round(r2.tvalues[x],2))
ev.to_csv('capex_events.csv',index=False)
