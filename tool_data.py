from fm import *
import json, warnings; warnings.filterwarnings('ignore')
info=pd.read_pickle('secinfo.pkl')
NQ=['AMD','AKAM','GOOGL','AMZN','AAPL','AMAT','AVGO','CDNS','CSCO','DE','INTC','IBM','KLAC','LRCX','MRVL','META','MCHP','MU','MSFT','NVDA','NXPI','ORCL','PLTR','PANW','QCOM','CRM','NOW','SNPS','TER','TSLA','WDAY','DT','CRDO']
HYP=['AMZN','MSFT','GOOGL','META','ORCL']
mem=[t for t in info.index if t not in NONMEM and t in R.columns]
obvious=set([t for t in mem if info.loc[t,'gsector']==45])|set(HYP)|set(NQ)|set(BASK)
univ=[t for t in mem if t not in obvious]
print('universe',len(univ),'obvious',len(obvious & set(mem)))
ai=days('ai'); pl=days('placebo')
def terc(score): return pd.qcut(score.rank(method='first'),3,labels=['Low','Medium','High'])
rows=[]
for d in ai+pl:
    e=max(x for x in ends if x<d); g=L[e].gamma.reindex(univ).dropna()
    b=terc(g); r=R.loc[d,g.index]*100
    m=r.groupby(b).mean()
    rows.append(dict(date=str(d.date()),kind='AI' if d in ai else 'Placebo',spx=round(S[d]*100,2),basket=round(B[d]*100,2),**{k:round(v,2) for k,v in m.items()},corr=round(np.corrcoef(g.loc[r.dropna().index],r.dropna())[0,1],2)))
T=pd.DataFrame(rows)
print(T.groupby('kind')[['Low','Medium','High','spx']].mean().round(2))
print('AI days High<Low:',(T[T.kind=='AI'].High<T[T.kind=='AI'].Low).sum(),'of',(T.kind=='AI').sum())
print('placebo High<Low:',(T[T.kind=='Placebo'].High<T[T.kind=='Placebo'].Low).sum(),'of',(T.kind=='Placebo').sum())
T.to_csv('tool_events.csv',index=False)
rows=[]
for d in ai+pl:
    e=max(x for x in ends if x<d); l=L[e].reindex(univ).dropna(subset=['gamma'])
    b=terc(l.gamma); r=R.loc[d,l.index]*100; ar=r-l.beta*S[d]*100
    rows.append(dict(kind='AI' if d in ai else 'Placebo',**{'raw_'+k:v for k,v in r.groupby(b).mean().items()},**{'adj_'+k:v for k,v in ar.groupby(b).mean().items()}))
U=pd.DataFrame(rows); print(U.groupby('kind').mean().round(2))
for k in ['AI','Placebo']:
    x=U[U.kind==k]; print(k,'raw gap',round((x.raw_High-x.raw_Low).mean(),2),'adj gap',round((x.adj_High-x.adj_Low).mean(),2),'adj High<Low',(x.adj_High<x.adj_Low).sum(),'/',len(x))
