import sys; sys.argv=['x']
exec(open('tool_data.py').read().split("rows=[]")[0])
import json
last=R.index[-1]
cur=loadings(last, mem+['STRL','TLN'])
g=cur.gamma
gu=g.reindex(univ).dropna()
q1,q2=gu.quantile([1/3,2/3])
print('last',last.date(),'cutoffs',round(q1,3),round(q2,3))
def tier(t,x):
    if t in obvious: return 'AI-labelled'
    return 'Low' if x<q1 else ('Medium' if x<q2 else 'High')
NAMES={'NOTE':''}
evs=ai+pl
LBL={'2025-01-27':'DeepSeek model release','2026-11-05':'AI stocks sell off after Nov 4 earnings','2026-10-30':'Microsoft signals capex slowdown','2026-11-20':'Latest: AI sell-off (Nov 20)','2026-06-05':'AI sell-off (Jun 5)'}
stocks_out=[]
for t in g.index:
    if t in ['STRL','TLN']: nm={'STRL':'Sterling Infrastructure','TLN':'Talen Energy'}[t]; grp='Spot check (not in S&P 500)'; sec=None
    else: nm=info.loc[t,'conm'].title(); grp=info.loc[t,'group']; sec=int(info.loc[t,'gsector'])
    rets=[None if pd.isna(R.loc[d,t]) else round(R.loc[d,t]*100,2) for d in evs]
    stocks_out.append(dict(t=t,n=nm,g=grp,s=sec,ai=round(float(g[t]),3),tier=tier(t,g[t]) if t not in ['STRL','TLN'] else 'Spot check',r=rets))
events=[dict(d=str(d.date()),k='AI' if d in ai else 'Placebo',spx=round(S[d]*100,2),bask=round(B[d]*100,2),lbl=LBL.get(str(d.date()),'')) for d in evs]
T=pd.read_csv('tool_events.csv')
proof=T.to_dict('records')
json.dump(dict(asof=str(last.date()),q1=round(q1,3),q2=round(q2,3),events=events,stocks=stocks_out,proof=proof),open('tool_data.json','w'))
df=pd.DataFrame(stocks_out); print(df.tier.value_counts())
top=df[df.tier=='High'].sort_values('ai',ascending=False); print(top[['t','n','g','ai']].head(25).to_string())
print(top.g.value_counts().head(8))
# latest event
i=[e['d'] for e in events].index('2026-11-20')
df['nov20']=[x[i] for x in df.r]
print(df.groupby('tier').nov20.mean().round(2))
D=json.load(open('tool_data.json'))
eidx={str(e.date()):k for k,e in enumerate(ends)}
D['ends']=[str(e.date()) for e in ends]
for s in D['stocks']:
    s['h']=[None if (s['t'] not in L[e].index or pd.isna(L[e].gamma.get(s['t']))) else round(float(L[e].gamma[s['t']]),3) for e in ends]
for ev in D['events']:
    d=pd.Timestamp(ev['d']); ev['e']=max(k for k,e in enumerate(ends) if e<d)
json.dump(D,open('tool_data.json','w'),separators=(',',':'))
