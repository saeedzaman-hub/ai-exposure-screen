import pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from fm import R,S,B,BASK
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#cccccc','axes.labelcolor':'#666666','xtick.color':'#666666','ytick.color':'#666666'})
BLUE,ORANGE,GRAY,INK,MUTE='#257de0','#f47230','#b3b3b3','#191919','#666666'
T=pd.read_pickle('buckets.pkl'); mem=pd.read_pickle('mem.pkl'); df=pd.read_pickle('step45.pkl')
# 1) bucket chart
ev=['DeepSeek day (Jan 27, 2025)','Microsoft capex cut (Oct 29-30, 2026)','Post-election AI sell-off (Nov 4-5, 2026)','Worst AI month (20 days to Nov 5, 2026)','Ordinary sell-off days, no AI news (avg of 15)']
lab=['DeepSeek day\nJan 27, 2025','Microsoft cuts capex\nOct 29-30, 2026','AI sell-off\nNov 4-5, 2026','Worst AI month\nto Nov 5, 2026','Ordinary sell-off\n(no AI news)']
T=T.set_index('event').loc[ev]
cols=[('Hidden AI (power, cooling, construction) (cap-wt)','Hidden AI: power, cooling, construction',ORANGE),('AI-labelled (tech + cloud giants) (cap-wt)','AI-labelled: tech and cloud giants',BLUE),('Rest of S&P 500 (cap-wt)','Rest of S&P 500',GRAY)]
fig,ax=plt.subplots(figsize=(11,5.6),dpi=200); x=np.arange(len(ev)); w=0.26
for i,(c,l,col) in enumerate(cols):
    v=T[c].values; bars=ax.bar(x+(i-1)*w,v,w-0.02,color=col,label=l,zorder=3)
    if col==ORANGE:
        for xi,vi in zip(x+(i-1)*w,v): ax.text(xi,vi-0.8,f'{vi:.0f}%',ha='center',va='top',fontsize=10,color=INK,fontweight='bold')
ax.axhline(0,color='#999999',lw=0.8,zorder=2); ax.set_xticks(x); ax.set_xticklabels(lab,fontsize=10)
ax.yaxis.grid(True,color='#eeeeee',zorder=0); ax.set_ylabel('Return over the episode, cap-weighted (%)')
ax.set_xlabel('Market episode (date)',labelpad=10); ax.set_ylim(-30,10); ax.legend(frameon=False,loc='lower right',fontsize=10)
ax.set_title("On AI sell-off days, the 'safe' stocks fell hardest. On ordinary sell-offs, they didn't.",loc='left',fontsize=13,color=INK,pad=14)
fig.text(0.01,0.01,'Source: Compustat daily prices (WRDS). Hidden AI = 14 S&P 500 stocks outside tech with high AI exposure scores. Chip basket stocks excluded.',fontsize=8,color=MUTE)
fig.tight_layout(rect=(0,0.03,1,1)); fig.savefig('charts/1_buckets_by_episode.png'); plt.close()
# 2) hidden names on Nov 4-5
h=df[df.hidden].sort_values('actual Nov 4-5 2026 %')
names={'BE':'Bloom Energy','VRT':'Vertiv','STRL':'Sterling','FIX':'Comfort Systems','GEV':'GE Vernova','TLN':'Talen Energy','VST':'Vistra','ETN':'Eaton','PWR':'Quanta','NRG':'NRG Energy','CEG':'Constellation','EME':'EMCOR','GNRC':'Generac','CAT':'Caterpillar','CMI':'Cummins','HUBB':'Hubbell'}
fig,ax=plt.subplots(figsize=(11,5.2),dpi=200); v=h['actual Nov 4-5 2026 %'].values
ax.bar(range(len(h)),v,0.7,color=ORANGE,zorder=3)
spx=((1+S['2026-11-04':'2026-11-05']).prod()-1)*100
ax.axhline(spx,color=BLUE,lw=1.5,ls='--',zorder=4,label=f'S&P 500 over the same two days: {spx:.1f}%'); ax.legend(frameon=False,loc='lower right',fontsize=10)
for i,vi in enumerate(v): ax.text(i,vi-0.6,f'{vi:.0f}%',ha='center',va='top',fontsize=9,color=INK)
ax.set_xticks(range(len(h))); ax.set_xticklabels([names.get(t,t) for t in h.index],rotation=40,ha='right',fontsize=9.5)
ax.axhline(0,color='#999999',lw=0.8); ax.yaxis.grid(True,color='#eeeeee',zorder=0); ax.set_ylim(-38,3); ax.set_ylabel('Return, Nov 4-5, 2026 (%)'); ax.set_xlabel('Company (classed as utility or industrial)',labelpad=10)
ax.set_title('Classed as utilities and industrials, these 16 stocks fell 7% to 32% in two days',loc='left',fontsize=13,color=INK,pad=12)
fig.text(0.01,0.01,'Source: Compustat daily prices (WRDS). Sterling and Talen are outside the S&P 500. Scores measured on data to June 2026, before the event.',fontsize=8,color=MUTE)
fig.tight_layout(rect=(0,0.03,1,1)); fig.savefig('charts/2_hidden_names_nov4_5.png'); plt.close()
# 3) out-of-sample DeepSeek
flag=['VST','CEG','VRT','PWR','EME','FIX','NRG','APP']; fn={**names,'APP':'AppLovin'}
r=R.loc['2025-01-27']*100; rest=r[[t for t in mem.index if t not in flag and not mem.loc[t,'ai_label']]].median()
vals=r[flag].sort_values()
fig,ax=plt.subplots(figsize=(10,5),dpi=200)
ax.bar(range(len(vals)),vals.values,0.65,color=ORANGE,zorder=3); ax.bar(len(vals)+0.6,rest,0.65,color=GRAY,zorder=3)
for i,vi in enumerate(vals.values): ax.text(i,vi-0.6,f'{vi:.0f}%',ha='center',va='top',fontsize=9.5,color=INK)
ax.text(len(vals)+0.6,rest+0.6,f'+{rest:.1f}%',ha='center',va='bottom',fontsize=9.5,color=INK)
ax.set_xticks(list(range(len(vals)))+[len(vals)+0.6]); ax.set_xticklabels([fn[t] for t in vals.index]+['Rest of S&P 500\n(median, ex tech)'],rotation=30,ha='right',fontsize=9.5)
ax.axhline(0,color='#999999',lw=0.8); ax.yaxis.grid(True,color='#eeeeee',zorder=0); ax.set_ylim(-34,5); ax.set_ylabel('Return on Jan 27, 2025 (%)'); ax.set_xlabel('Stock flagged by our score in Dec 2024 (orange) vs. the rest of the market (gray)',labelpad=10)
ax.set_title('Flagged a month early: the 8 non-tech stocks our score picked in Dec 2024\nfell a median 20% on DeepSeek day',loc='left',fontsize=13,color=INK,pad=12)
fig.text(0.01,0.01,'Source: Compustat daily prices (WRDS). Scores use only data through Dec 31, 2024.',fontsize=8,color=MUTE)
fig.tight_layout(rect=(0,0.03,1,1)); fig.savefig('charts/3_out_of_sample_deepseek.png'); plt.close()
print('ok')
