import pandas as pd
G={1010:'Energy',1510:'Materials',2010:'Capital Goods',2020:'Commercial & Professional Services',2030:'Transportation',2510:'Automobiles & Components',2520:'Consumer Durables & Apparel',2530:'Consumer Services',2550:'Consumer Discretionary Distribution & Retail',3010:'Consumer Staples Distribution & Retail',3020:'Food, Beverage & Tobacco',3030:'Household & Personal Products',3510:'Health Care Equipment & Services',3520:'Pharma, Biotech & Life Sciences',4010:'Banks',4020:'Financial Services',4030:'Insurance',4510:'Software & Services',4520:'Technology Hardware & Equipment',4530:'Semiconductors & Semiconductor Equipment',5010:'Telecommunication Services',5020:'Media & Entertainment',5510:'Utilities',6010:'Equity Real Estate (REITs)',6020:'Real Estate Management & Development'}
f=pd.read_csv('raw/funda_gics.csv',dtype={'gvkey':str})
f['dd']=pd.to_datetime(f.datadate); f=f.sort_values('dd').drop_duplicates('gvkey',keep='last')
c=pd.read_csv('raw/sp500_constituents.csv',dtype={'gvkey':str})
m=c.merge(f[['gvkey','conm','gsector','ggroup','gsubind']],on='gvkey',how='left')
R=pd.read_pickle('R.pkl')
# map constituent tic to panel tk (panel uses latest Compustat tic)
import numpy as np
m['tk']=m.tic.where(m.tic.isin(R.columns))
miss=m[m.tk.isna()]; print('unmatched tics:',miss.tic.tolist())
extra=pd.DataFrame([dict(tk='STRL',conm='STERLING INFRASTRUCTURE',gsector=20,ggroup=2010),dict(tk='CRDO',conm='CREDO TECHNOLOGY',gsector=45,ggroup=4530),dict(tk='TLN',conm='TALEN ENERGY',gsector=55,ggroup=5510)])
s=pd.concat([m.dropna(subset=['tk'])[['tk','conm','gsector','ggroup','gsubind']],extra])
s['group']=s.ggroup.map(G)
print(s.group.isna().sum(),'missing groups'); print(s.group.value_counts().head(30))
s.set_index('tk').to_pickle('secinfo.pkl'); s.set_index('tk').group.to_pickle('sector.pkl')
