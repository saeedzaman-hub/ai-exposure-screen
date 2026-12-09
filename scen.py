from fm import *
mem=pd.read_pickle('mem.pkl'); df=pd.read_pickle('step45.pkl')
allm=df[df.member].copy()   # incl basket stocks for full S&P
EP={'Mild: Microsoft capex cut (2 days)':('2026-10-29','2026-10-30'),
    'Medium: DeepSeek day (1 day)':('2025-01-27','2025-01-27'),
    'Severe: worst AI month (20 days to Nov 5, 2026)':(str(R.index[R.index.get_loc(pd.Timestamp('2026-11-05'))-19].date()),'2026-11-05')}
port={'S&P 500':allm.index,'Utilities sector':allm.index[allm.gsector==55],'Industrials sector':allm.index[allm.gsector==20]}
rows=[]
for pn,ix in port.items():
    w=allm.loc[ix,'w']; w=w/w.sum(); hid=allm.loc[ix,'hidden']
    for en,(a,b) in EP.items():
        r=((1+R.loc[a:b,ix]).prod()-1).fillna(0)
        tot=(w*r).sum(); hc=(w[hid]*r[hid]).sum(); rest=(w[~hid]*r[~hid]).sum()/w[~hid].sum()
        rows.append(dict(portfolio=pn,scenario=en,hidden_weight_pct=round(w[hid].sum()*100,1),portfolio_return_pct=round(tot*100,1),
            hidden_names_return_pct=round((w[hid]*r[hid]).sum()/w[hid].sum()*100,1),rest_return_pct=round(rest*100,1),
            loss_from_hidden_per_1bn_musd=round(hc*1000,1),share_of_portfolio_loss_from_hidden_pct=round(hc/tot*100,0) if tot<0 else None))
X=pd.DataFrame(rows); pd.set_option('display.width',250); print(X.to_string(index=False)); X.to_pickle('scen.pkl')
