from fm import *
import warnings; warnings.filterwarnings('ignore')
info=pd.read_pickle('secinfo.pkl')
HYP=['AMZN','MSFT','GOOGL','META','ORCL']
ailab=[t for t in info.index if info.loc[t,'gsector']==45]+HYP
utilcap=[t for t in info.index if info.loc[t,'ggroup'] in (5510,2010)]
rows=[]
def add(name,dl,**kw):
    o,C,ts=fmrun(dl,**kw); rows.append((name,len(dl),round(o.loc['ai','coef'],2),round(o.loc['ai','t'],1),round((C.ai<0).mean(),2))); return o,C
ai=days('ai'); pl=days('placebo')
o,C=add('Baseline: AI sell-off days',ai); base=o
add('Placebo: market sell-offs, no AI shock',pl)
add('Excluding AI-labelled stocks (IT sector + hyperscalers)',ai,excl=ailab)
add('Excluding utilities and capital goods',ai,excl=utilcap)
add('Excluding DeepSeek day',[d for d in ai if str(d.date())!='2025-01-27'])
add('2025 to 2026 only',[d for d in ai if d.year>2024])
add('Cutoff -3%',days('ai',cut=-0.03)); add('Cutoff -4%',days('ai',cut=-0.04))
add('Basket beta 2.2 in day definition',days('ai',k=2.2))
add('No sector fixed effects',ai,sector=False)
tab=pd.DataFrame(rows,columns=['Specification','Days','Coef (% per 1 SD)','FM t-stat','Share of days negative'])
print(base.round(2).to_string()); print(tab.to_string(index=False))
# permutation: shuffle ai loading within sector each day
rng=np.random.default_rng(0); null=[]
dfs=[build(d) for d in ai]
for it in range(200):
    co=[]
    for df in dfs:
        df2=df.copy(); sec=df2.index.map(SECT).fillna('NA')
        df2['ai']=df2.groupby(sec)['ai'].transform(lambda s: rng.permutation(s.values))
        co.append(cs(df2).params['ai'])
    co=np.array(co); null.append(co.mean()/(co.std(ddof=1)/np.sqrt(len(co))))
null=np.array(null); print('perm null t 1st/99th pct',np.percentile(null,[1,99]).round(2),'min',null.min().round(2))
tab.to_csv('robustness.csv',index=False); C.to_csv('fm_daily_coefs.csv')
pd.Series(null).to_csv('perm_null.csv',index=False)
