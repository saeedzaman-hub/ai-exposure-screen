import pandas as pd, numpy as np
# direction coding by calendar quarter, from the exact quotes and notes in the team sheet.
# 'F' suffix = first guidance for a new fiscal year (judged vs prior hints/actuals); None = no usable guidance
C={
'MSFT':['0','-1','0','0','1','1','0','1','1','0','0','0','0','1','1','0','1F','0','-1'],
'META':['0','1','1F','-1','0','-1','1F','1','1','1','1','1F','1','1','1','1F','1','1','1'],
'AMZN':['0','0','0',None,'-1F','0','0','1F','1','0','1','1F','0','1','1','1F','0','1','0'],
'GOOGL':['0','-1',None,'-1F','1','1','0','1F','1','0','0','1F','0','1','1','1F','0','1','0'],
'ORCL':[None]*8+['0',None,'1F','0',None,'1F','1','1','0','1F','0'],
}
g=pd.read_pickle('guid.pkl')
qs=[f'CY{y} Q{q}' for y in range(2022,2027) for q in range(1,5) if not (y==2026 and q==4)]
rows=[]
for t,codes in C.items():
    for q,c in zip(qs,codes):
        r=g[(g.tic==t)&(g.cq==q)].iloc[0]
        chg=pd.to_numeric(r.chg,errors='coerce')
        if t=='MSFT' and q=='CY2026 Q2': chg=0.0
        if t=='GOOGL' and q=='CY2026 Q1': chg=0.0
        rows.append(dict(tic=t,cq=q,date=pd.Timestamp(r.date),dir=None if c is None else int(c.rstrip('F')),first=(c or '').endswith('F'),pct=chg,capex=pd.to_numeric(r.capex,errors='coerce')))
ev=pd.DataFrame(rows)
ev.to_csv('guidance_coded.csv',index=False)
print(ev.dropna(subset=['dir']).groupby('tic').dir.value_counts().unstack(fill_value=0))
print('usable',ev.dir.notna().sum(),'numeric pct',ev.pct.notna().sum())
