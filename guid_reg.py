import pandas as pd, numpy as np, statsmodels.api as sm
R=pd.read_pickle('R.pkl'); B=R[['NVDA','AVGO','AMD','MU','ANET','MRVL']].mean(axis=1); S=R.SPY; idx=R.index
ev=pd.read_csv('guidance_coded.csv',parse_dates=['date']).dropna(subset=['dir'])
def win(d): p=idx.searchsorted(d,side='right'); return idx[p:p+2]
def bb(d): w=idx[idx<d][-250:]; return np.polyfit(S[w],B[w],1)[0]
ev['w0']=ev.date.map(lambda d: win(d)[0])
ev['bar']=[(B[win(d)]-bb(d)*S[win(d)]).sum()*100 for d in ev.date]
ev['hyp']=[(R.loc[win(d),t]-S[win(d)]).sum()*100 for d,t in zip(ev.date,ev.tic)]
ev['bar_d1']=[(B[win(d)[:1]]-bb(d)*S[win(d)[:1]]).sum()*100 for d in ev.date]
def reg(d,x,y='bar',ctrl=None):
    X=d[[x]+(ctrl or [])].astype(float); r=sm.OLS(d[y],sm.add_constant(X)).fit(cov_type='cluster',cov_kwds={'groups':d.w0.astype('int64')})
    return round(r.params[x],2),round(r.tvalues[x],2),len(d)
out=[]
out.append(('All events: raised/maintained/cut',)+reg(ev,'dir'))
out.append(('  + control for hyperscaler own move',)+reg(ev,'dir',ctrl=['hyp']))
out.append(('  day-1 only window',)+reg(ev,'dir','bar_d1'))
out.append(('Excluding first-guidance rows',)+reg(ev[~ev['first']],'dir'))
out.append(('2024 to 2026 only',)+reg(ev[ev.date>='2024-01-01'],'dir'))
nm=ev.dropna(subset=['pct']).copy(); nm['pct100']=nm.pct*100
out.append(('Numeric % change only (per 1% change)',)+reg(nm,'pct100'))
# date-level aggregation
dl=ev.groupby('w0').agg(dir=('dir','sum'),bar=('bar','first')).reset_index()
r=sm.OLS(dl.bar,sm.add_constant(dl.dir)).fit(cov_type='HC1'); out.append(('Date-level (sum of directions per date)',round(r.params.dir,2),round(r.tvalues.dir,2),len(dl)))
print(pd.DataFrame(out,columns=['Spec','Coef (basket %, 2-day)','t','N']).to_string(index=False))
print('\nMean basket 2-day AR by direction:'); print(ev.groupby('dir').bar.agg(['mean','count','median']).round(2))
cuts=ev[ev.dir==-1][['tic','cq','date','bar','hyp']]; print(cuts.round(2).to_string())
ev.to_csv('guidance_events_with_returns.csv',index=False)
