import fm, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
from fm import R,S
NQ=['AMD','AKAM','GOOGL','AMZN','AAPL','AMAT','AVGO','CDNS','CSCO','DE','INTC','IBM','KLAC','LRCX','MRVL','META','MCHP','MU','MSFT','NVDA','NXPI','ORCL','PLTR','PANW','QCOM','CRM','NOW','SNPS','TER','TSLA','WDAY','DT','CRDO']
NQ=[t for t in NQ if t in R.columns]; print(len(NQ),'NQINTEL US names in panel')
B2=R[NQ].mean(axis=1)
# swap basket in fm module
fm.B=B2; fm.BASK=NQ
fm.stocks=[c for c in R.columns if c not in NQ+['SPY','QQQ']+fm.NONMEM]
fm.L={e:fm.loadings(e,fm.stocks+fm.NONMEM) for e in fm.ends}
k=np.polyfit(S['2023':],B2['2023':],1)[0]; print('NQ basket beta',round(k,2))
old=fm.days('ai')  # note: days() uses fm.B now
# keep original 32 days (chip-defined) for comparability
import importlib
orig=pd.read_csv('fm_daily_coefs.csv',index_col=0,parse_dates=True).index.tolist()
for nm,dl in [('Original 32 AI days, NQINTEL basket',orig),('Placebo days (original)',None)]:
    if dl is None:
        Bc=R[['NVDA','AVGO','AMD','MU','ANET','MRVL']].mean(axis=1); m=(S<=-0.015)&((Bc-1.6*S).abs()<=0.01)&(R.index>='2024-01-01'); dl=list(R.index[m])
    o,C,ts=fm.fmrun(dl); print(nm,len(dl),'coef',round(o.loc['ai','coef'],2),'t',round(o.loc['ai','t'],1),'neg share',round((C.ai<0).mean(),2))
l=fm.L[fm.ends[-1]]
hid=['BE','VRT','STRL','FIX','GEV','TLN','VST','ETN','PWR','NRG','CEG','EME','GNRC','CAT','CMI','HUBB']
print('hidden names loading on NQINTEL basket (pctile of all):'); pct=l.gamma.rank(pct=True)
print((pct[[h for h in hid if h in pct.index]]*100).round(0).sort_values(ascending=False).to_string())
