import pandas as pd, numpy as np
a=pd.read_csv('raw/rguslu0ql1paeuig.csv',dtype={'gvkey':str,'iid':str})
b=pd.read_csv('raw/moiszkywcajp5rwg.csv',dtype={'gvkey':str,'iid':str})
d=pd.concat([a,b],ignore_index=True)
d['date']=pd.to_datetime(d['datadate'],format='%m/%d/%Y')
print('rows',len(d),'tickers',d.tic.nunique(),'dates',d.date.min().date(),d.date.max().date())
print(b.groupby('tic').agg(n=('iid','size'),iid=('iid',lambda s: sorted(set(s)))))
print(a.groupby('gvkey').iid.nunique().value_counts())
# keep primary issue per gvkey from constituent file; else most common iid
c=pd.read_csv('raw/sp500_constituents.csv',dtype={'gvkey':str,'iid':str})
prim=dict(zip(c.gvkey,c.iid))
d['keep']=d.iid.eq(d.gvkey.map(prim).fillna(d.iid))
d=d[d.keep]
# non-members: keep iid with most rows
nm=d[~d.gvkey.isin(prim)]
best=nm.groupby(['gvkey','iid']).size().reset_index().sort_values(0).drop_duplicates('gvkey',keep='last')
d=d[d.gvkey.isin(prim)|d.set_index(['gvkey','iid']).index.isin(list(zip(best.gvkey,best.iid)))]
d=d.sort_values(['gvkey','iid','date'])
d['trfd']=d.groupby(['gvkey','iid'])['trfd'].ffill().fillna(1.0)
d['ri']=d.prccd/d.ajexdi*d.trfd
d['ret']=d.groupby(['gvkey','iid'])['ri'].pct_change()
d['mcap']=d.prccd*d.cshoc
d['key']=np.where(d.gvkey.isin(prim),d.gvkey,d.tic)
# ticker for each key = latest tic
lt=d.sort_values('date').groupby('key').tic.last()
d['tk']=d.key.map(lt)
print('dup key-date',d.duplicated(['key','date']).sum())
d=d.drop_duplicates(['key','date'])
R=d.pivot(index='date',columns='tk',values='ret')
M=d.pivot(index='date',columns='tk',values='mcap')
# keep trading days where SPY present
R=R[R['SPY'].notna()]
M=M.loc[R.index]
print('panel',R.shape, 'extreme rets >100%:',(R.abs()>1).sum().sum())
R.to_pickle('R.pkl'); M.to_pickle('M.pkl')
print(R[['SPY','QQQ','NVDA','AVGO','AMD','MU','ANET','MRVL']].describe().T[['count','mean','std']])
