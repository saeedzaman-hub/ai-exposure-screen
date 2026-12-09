from fm import *
info=pd.read_pickle('secinfo.pkl')
HYP=['AMZN','MSFT','GOOGL','META','ORCL']
def load2(end,cols,win=250):
    idx=R.index[R.index<=end][-win:]; out={}
    for c in cols:
        y=R.loc[idx,c]; m=y.notna()
        if m.sum()<200: continue
        X=np.column_stack([np.ones(m.sum()),S[idx][m],B[idx][m]])
        a,b2,g=np.linalg.lstsq(X,y[m].values,rcond=None)[0]
        bm=np.polyfit(S[idx][m],y[m].values,1)[0]
        out[c]=dict(b2=b2,gamma=g,beta=bm)
    return pd.DataFrame(out).T
allc=[c for c in R.columns if c not in ('SPY','QQQ')]
Lt=load2(pd.Timestamp('2026-06-30'),allc)     # latest, used for ranking + scenarios
Ld=load2(pd.Timestamp('2024-12-31'),allc)     # pre-DeepSeek, for validation
df=Lt.join(info[['conm','gsector','ggroup','group']],how='inner')
df['ai_label']=(df.gsector==45)|df.index.isin(HYP)
mc=M.ffill().iloc[-1]; mem=[t for t in df.index if t not in NONMEM]
df['w']=0.0; df.loc[mem,'w']=mc[mem]/mc[mem].sum()
df['member']=df.index.isin(mem)
df['hidden']=(~df.ai_label)&(df.gamma>=0.2)
df['rank']=df.gamma.rank(ascending=False).astype(int)
df['pctile']=(df.gamma.rank(pct=True)*100).round(0)
# scenarios: (SPY move, basket move) from real episodes
SC={'Mild: Microsoft capex cut (Oct 29-30, 2026)':(-0.021,-0.111),
    'Medium: Oct-Nov 2026 AI sell-off (worst 20 days)':(-0.053,-0.319),
    'Severe: 2022 chip bear market (peak to trough)':(-0.242,-0.502)}
for k,(s,b) in SC.items():
    df[k+' | market part']=df.b2*s*100; df[k+' | AI part']=df.gamma*b*100; df[k]=df[k+' | market part']+df[k+' | AI part']
# actual returns for validation
def cum(days,cols): return ((1+R.loc[days,cols]).prod()-1)*100
d45=[pd.Timestamp('2026-11-04'),pd.Timestamp('2026-11-05')]; dms=[pd.Timestamp('2026-10-29'),pd.Timestamp('2026-10-30')]
df['actual Nov 4-5 2026 %']=cum(d45,df.index)
df['actual Oct 29-30 2026 %']=cum(dms,df.index)
df['actual DeepSeek day %']=R.loc['2025-01-27',df.index]*100
# validation: predicted from loadings measured BEFORE the event
def pred(L,days):
    s=(1+S[days]).prod()-1; b=(1+B[days]).prod()-1; return (L.b2*s+L.gamma*b)*100
val=[]
for nm,L,days in [('Microsoft cut, Oct 29-30 2026',Lt,dms),('Nov 4-5 2026',Lt,d45),('DeepSeek day, Jan 27 2025',Ld,[pd.Timestamp('2025-01-27')])]:
    p=pred(L,days).reindex(df.index); a=cum(days,df.index)
    m=p.notna()&a.notna()&df.member&~df.index.isin(BASK)
    nh=m&df.hidden; ctrl=m&(df.gamma.abs()<0.05)
    # naive model: market beta only
    s=(1+S[days]).prod()-1; naive=(df.beta*s*100)
    val.append(dict(event=nm,corr_pred_actual=round(np.corrcoef(p[m],a[m])[0,1],2),corr_marketbeta_only=round(np.corrcoef(naive[m],a[m])[0,1],2),
        hidden14_pred=round(p[nh].mean(),1),hidden14_actual=round(a[nh].mean(),1),lowAI_pred=round(p[ctrl].mean(),1),lowAI_actual=round(a[ctrl].mean(),1),
        mkt=round(s*100,1)))
V=pd.DataFrame(val); print(V.to_string(index=False))
# portfolios
port={'S&P 500':df.member,'Utilities sector':df.member&(df.gsector==55),'Industrials sector':df.member&(df.gsector==20),
      'Information technology':df.member&(df.gsector==45),'S&P 500 ex tech and hyperscalers':df.member&~df.ai_label}
rows=[]
for pn,mask in port.items():
    w=df.w[mask]/df.w[mask].sum(); r=dict(portfolio=pn,stocks=int(mask.sum()),hidden_weight_pct=round((w*df.hidden[mask]).sum()*100,1))
    for k in SC:
        r[k]=round((w*df[k][mask]).sum(),1); r[k+' | AI part']=round((w*df[k+' | AI part'][mask]).sum(),1)
        if pn!='S&P 500' and pn!='Information technology':
            hid=mask&df.hidden; r[k+' | AI part from hidden names']=round((w[hid]*df.loc[hid,k+' | AI part']).sum(),1)
    rows.append(r)
P=pd.DataFrame(rows); pd.set_option('display.width',250); print(P.T.to_string())
# portfolio actual vs predicted (validation)
for pn,mask in port.items():
    w=df.w[mask]/df.w[mask].sum()
    print(pn,'Nov4-5 actual',round((w*df['actual Nov 4-5 2026 %'][mask]).sum(),1),'pred',round((w*pred(Lt,d45).reindex(df.index)[mask]).sum(),1),
          '| MSFT cut actual',round((w*df['actual Oct 29-30 2026 %'][mask]).sum(),1),'pred',round((w*pred(Lt,dms).reindex(df.index)[mask]).sum(),1))
df.to_pickle('step45.pkl'); V.to_pickle('val.pkl'); P.to_pickle('port.pkl')
print(df[df.hidden].sort_values('gamma',ascending=False)[['conm','group','gamma','rank','actual Nov 4-5 2026 %','actual DeepSeek day %']].round(2).to_string())
