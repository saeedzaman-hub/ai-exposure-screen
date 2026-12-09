from fm import *
df=pd.read_pickle('step45.pkl')
mem=df[df.member & ~df.index.isin(BASK)].copy()
mem['bucket']=np.where(mem.ai_label,'AI-labelled (tech + cloud giants)',np.where(mem.hidden,'Hidden AI (power, cooling, construction)','Rest of S&P 500'))
def cum(a,b): 
    d=R.loc[a:b]; return ((1+d).prod()-1)*100
EP={'Microsoft capex cut (Oct 29-30, 2026)':('2026-10-29','2026-10-30'),
    'Post-election AI sell-off (Nov 4-5, 2026)':('2026-11-04','2026-11-05'),
    'DeepSeek day (Jan 27, 2025)':('2025-01-27','2025-01-27'),
    'Worst AI month (20 days to Nov 5, 2026)':(str(R.index[R.index.get_loc(pd.Timestamp('2026-11-05'))-19].date()),'2026-11-05')}
# placebo-style: ordinary market sell-offs (no AI shock): average over 15 placebo days
pl=days('placebo')
rows=[]
for nm,(a,b) in EP.items():
    r=cum(a,b); sp=((1+S[a:b]).prod()-1)*100
    g=mem.assign(ret=r.reindex(mem.index)).groupby('bucket').apply(lambda x: np.average(x.ret.dropna(),weights=x.w[x.ret.notna()]))
    ge=mem.assign(ret=r.reindex(mem.index)).groupby('bucket').ret.median()
    rows.append(dict(event=nm,SP500=round(sp,1),**{k+' (cap-wt)':round(v,1) for k,v in g.items()},**{k+' (median)':round(v,1) for k,v in ge.items()}))
pr=R.loc[pl]*100
g=mem.assign(ret=pr.mean().reindex(mem.index)).groupby('bucket').apply(lambda x: np.average(x.ret.dropna(),weights=x.w[x.ret.notna()]))
rows.append(dict(event='Ordinary sell-off days, no AI news (avg of 15)',SP500=round(S[pl].mean()*100,1),**{k+' (cap-wt)':round(v,1) for k,v in g.items()}))
T=pd.DataFrame(rows); pd.set_option('display.width',300); print(T.T.to_string())
print(mem.groupby('bucket').agg(n=('w','size'),weight=('w','sum'),gamma=('gamma','median')).round(3))
T.to_pickle('buckets.pkl'); mem.to_pickle('mem.pkl')
