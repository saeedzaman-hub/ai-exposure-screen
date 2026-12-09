import pandas as pd, numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as L
df=pd.read_pickle('step45.pkl'); T=pd.read_pickle('buckets.pkl'); X=pd.read_pickle('scen.pkl')
rob=pd.read_csv('robustness.csv'); gev=pd.read_csv('guidance_events_with_returns.csv')
F=Font(name='Arial',size=10); HB=Font(name='Arial',size=10,bold=True,color='FFFFFF'); HF=PatternFill('solid',fgColor='1F3864'); TT=Font(name='Arial',size=12,bold=True); N=Font(name='Arial',size=9,italic=True,color='666666')
wb=Workbook()
def sheet(name,title,note,cols,rows,widths,fmts=None,start=4):
    ws=wb.active if wb.active.title=='Sheet' else wb.create_sheet(); ws.title=name
    ws['A1']=title; ws['A1'].font=TT; ws['A2']=note; ws['A2'].font=N
    for j,c in enumerate(cols,1):
        x=ws.cell(start,j,c); x.font=HB; x.fill=HF; x.alignment=Alignment(wrap_text=True,vertical='top'); ws.column_dimensions[L(j)].width=widths[j-1]
    for i,r in enumerate(rows,start+1):
        for j,v in enumerate(r,1):
            if isinstance(v,float) and np.isnan(v): v=None
            if isinstance(v,(np.floating,)): v=float(v)
            if isinstance(v,(np.integer,)): v=int(v)
            c=ws.cell(i,j,v); c.font=F
            if fmts and fmts.get(j): c.number_format=fmts[j]
    ws.row_dimensions[start].height=42; ws.freeze_panes=ws.cell(start+1,1); return ws
src='Source: Compustat daily prices via WRDS, Jan 2021 to Nov 20, 2026; Python model (fm.py, step45.py). Values are model outputs pasted from Python.'
# 1 Ranking
d=df.sort_values('gamma',ascending=False)
rows=[[int(r['rank']),t,r.conm.title(),r.group,'Yes' if r.ai_label else 'No','Yes' if r.hidden else 'No','Yes' if r.member else 'No (extra)',r.gamma,r.beta,r['actual DeepSeek day %'],r['actual Oct 29-30 2026 %'],r['actual Nov 4-5 2026 %']] for t,r in d.iterrows()]
sheet('Ranking','AI exposure score: every S&P 500 stock, ranked',src+' Score = loading on the AI chip basket, controlling for the market, 250 days to Jun 30, 2026.',
 ['Rank','Ticker','Company','GICS industry group','AI-labelled (IT sector or cloud giant)','Hidden AI (not AI-labelled, score >= 0.2)','In S&P 500','AI exposure score','Market beta','DeepSeek day return (%)','Microsoft cut, Oct 29-30 2026 (%)','Nov 4-5 2026 (%)'],rows,[7,8,30,30,14,14,11,11,10,12,12,12],{8:'0.00',9:'0.00',10:'0.0',11:'0.0',12:'0.0'})
# 2 Hidden
h=d[d.hidden]; rows=[[int(r['rank']),t,r.conm.title(),r.group,r.gamma,r['actual DeepSeek day %'],r['actual Nov 4-5 2026 %'],'' ] for t,r in h.iterrows()]
sheet('Hidden AI stocks','The hidden list: stocks outside tech that trade like AI stocks',src+' Last column is for the team: one-line supply-chain story (fill from Stock Stories tab).',
 ['Rank (of all)','Ticker','Company','GICS industry group','AI exposure score','DeepSeek day (%)','Nov 4-5 2026 (%)','How AI spending reaches them (team)'],rows,[10,8,28,26,12,12,12,50],{5:'0.00',6:'0.0',7:'0.0'})
# 3 Buckets
cols=['Episode','S&P 500 (%)','Hidden AI, cap-wt (%)','AI-labelled, cap-wt (%)','Rest of S&P 500, cap-wt (%)']
rows=[[r.event,r.SP500,r['Hidden AI (power, cooling, construction) (cap-wt)'],r['AI-labelled (tech + cloud giants) (cap-wt)'],r['Rest of S&P 500 (cap-wt)']] for _,r in T.iterrows()]
ws=sheet('Buckets','Returns by bucket: AI episodes vs ordinary sell-offs',src+' Chip basket stocks (NVDA, AVGO, AMD, MU, ANET, MRVL) excluded. Hidden list from Jun 2026 scores.',cols,rows,[48,12,14,14,16],{2:'0.0',3:'0.0',4:'0.0',5:'0.0'})
n=len(rows); r0=5; ws.cell(r0+n+1,1,'Gap: hidden minus rest (percentage points)').font=Font(name='Arial',size=10,bold=True)
for i in range(n): ws.cell(r0+i,6,f'=C{r0+i}-E{r0+i}').number_format='0.0'
ws.cell(4,6,'Hidden minus rest (pp)').font=HB; ws.cell(4,6).fill=HF; ws.column_dimensions['F'].width=14
# 4 Scenarios
ws=wb.create_sheet('Scenarios'); ws['A1']='Scenario simulation: replaying real AI sell-offs on sector portfolios'; ws['A1'].font=TT
ws['A2']=src+' Portfolios cap-weighted with current S&P 500 members. Loss per $1bn = formula on the return columns.'; ws['A2'].font=N
ws['A3']='Input: portfolio size ($m)'; ws['A3'].font=Font(name='Arial',size=10,bold=True); ws['B3']=1000; ws['B3'].fill=PatternFill('solid',fgColor='FFF2CC'); ws['B3'].font=F
cols=['Portfolio','Scenario','Hidden AI weight in portfolio (%)','Portfolio return (%)','Hidden names return (%)','Rest of portfolio return (%)','$ lost or gained on hidden names ($m)','$ result on rest ($m)']
for j,c in enumerate(cols,1):
    x=ws.cell(5,j,c); x.font=HB; x.fill=HF; x.alignment=Alignment(wrap_text=True,vertical='top'); ws.column_dimensions[L(j)].width=[20,44,14,12,12,12,16,14][j-1]
for i,(_,r) in enumerate(X.iterrows(),6):
    for j,v in enumerate([r.portfolio,r.scenario,r.hidden_weight_pct,r.portfolio_return_pct,r.hidden_names_return_pct,r.rest_return_pct],1):
        c=ws.cell(i,j,v); c.font=F
    ws.cell(i,7,f'=$B$3*C{i}/100*E{i}/100').number_format='0.0'; ws.cell(i,8,f'=$B$3*(100-C{i})/100*F{i}/100').number_format='0.0'
    for j in (7,8): ws.cell(i,j).font=F
ws.row_dimensions[5].height=56; ws.freeze_panes='A6'
# 5 Validation + robustness
ws=sheet('Proof','Proof: score predicts AI sell-off losses (Fama-MacBeth, 32 AI sell-off days)',src+' Each day: cross-section of abnormal returns on z-scored AI score + market beta, Nasdaq beta, volatility, momentum, size, industry-group dummies.',
 list(rob.columns),rob.values.tolist(),[52,8,16,12,16],{3:'0.00',4:'0.0',5:'0.00'})
k=len(rob)+7
ws.cell(k,1,'Out-of-sample: scores built on data to Dec 31, 2024; DeepSeek day was Jan 27, 2025').font=Font(name='Arial',size=10,bold=True)
ws.cell(k+1,1,'8 flagged non-tech stocks (VST, CEG, VRT, PWR, EME, FIX, NRG, APP): median return').font=F; ws.cell(k+1,2,-20.0).font=F
ws.cell(k+2,1,'Rest of S&P 500 excluding tech: median return').font=F; ws.cell(k+2,2,1.4).font=F
ws.cell(k+3,1,'Within-sector permutation test (200 shuffles): most negative t-stat from chance').font=F; ws.cell(k+3,2,-2.36).font=F
# 6 Guidance test
g=gev[['tic','cq','date','dir','pct','bar']].copy()
rows=[[r.tic,r.cq,str(r.date)[:10],{1:'Raised',0:'Maintained',-1:'Cut'}[int(r.dir)],r.pct*100 if pd.notna(r.pct) else None,r.bar] for _,r in g.iterrows()]
ws=sheet('Capex guidance test','Capex guidance changes vs AI basket reaction (supporting evidence)','Source: team Capex Guidance tab (coded by Saeed); basket 2-day abnormal return from WRDS. Result: raised +0.5%, maintained -0.1%, cut -0.5% on average; t = 1.3 (not significant).',
 ['Company','Calendar quarter','Release date','Guidance change (coded)','Numeric change (%)','AI basket 2-day reaction vs market (%)'],rows,[10,12,12,16,14,18],{5:'0.0',6:'0.0'})
m=len(rows)+5
for i,lab in enumerate(['Raised','Maintained','Cut']):
    ws.cell(m+1+i,4,lab).font=F; ws.cell(m+1+i,5,'Average reaction').font=F
    c=ws.cell(m+1+i,6,f'=AVERAGEIF(D5:D{m-1},"{lab}",F5:F{m-1})'); c.number_format='0.00'; c.font=F
wb.save('AI_Capex_Results_v1.xlsx'); print('saved')
