"""Final step for the tool: top-10% / top-third groups and the ten-group (decile) proof table.
Run after tool_export.py. Reads and rewrites tool/data.json."""
exec(open('tool_data.py').read().split("rows=[]")[0])
import json
D=json.load(open('tool/data.json'))
last=R.index[-1]; cur=loadings(last, univ); gu=cur.gamma.dropna()
q67,q90=gu.quantile([2/3,.9]); D['q1']=round(q67,3); D['q2']=round(q90,3)
for s in D['stocks']:
    if s['tier']=='AI-labelled': continue
    s['tier']='High' if s['ai']>=q90 else ('Medium' if s['ai']>=q67 else 'Low')
rows=[]
for d in ai+pl:
    e=max(x for x in ends if x<d); g=L[e].gamma.reindex(univ).dropna()   # scores known before the day only
    dec=pd.qcut(g.rank(method='first'),10,labels=range(1,11)); r=R.loc[d,g.index]*100
    rows.append(dict(date=str(d.date()),kind='AI' if d in ai else 'Placebo',spx=round(S[d]*100,2),dec=[round(v,2) for v in r.groupby(dec).mean().values]))
D['proof']=rows
json.dump(D,open('tool/data.json','w'),separators=(',',':'))
