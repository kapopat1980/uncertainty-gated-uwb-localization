"""Recompute reported aggregate results and figures from saved derived error rows.
Does not rerun positioning on original radio packets; see README."""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from pathlib import Path
from scipy.stats import wilcoxon
R=Path(__file__).resolve().parents[1]/'results'; F=R.parent/'figures'
df=pd.concat([pd.read_csv(R/f'util_const{c}_real_raw.csv').assign(constellation=c) for c in range(1,5)],ignore_index=True)
methods=['all_linear','all_robust','quality4','geom4','proposed4']
def stats(x):
 return dict(n=len(x),mean_m=x.mean(),median_m=x.median(),rmse_m=np.sqrt(np.mean(x*x)),p90_m=x.quantile(.9),p95_m=x.quantile(.95))
pool=[]; cross=[]; tests=[]
for td in [2,3]:
 sub=df[df.tdoa==td]
 for m in methods:
  x=sub[sub.method==m].error_m
  pool.append(dict(tdoa=td,method=m,**stats(x)))
  for c in range(1,5):
   q=sub[(sub.method==m)&(sub.constellation==c)]
   cross.append(dict(constellation=c,tdoa=td,method=m,**stats(q.error_m),mean_k=q.k.mean()))
  if m!='all_robust':
   a=sub[sub.method=='all_robust'][['constellation','file','window','error_m']].rename(columns={'error_m':'base'})
   b=sub[sub.method==m][['constellation','file','window','error_m']].rename(columns={'error_m':'test'})
   q=a.merge(b,on=['constellation','file','window']); w,p=wilcoxon(q.test,q.base)
   tests.append(dict(tdoa=td,method=m,n=len(q),mean_diff_m=np.mean(q.test-q.base),median_diff_m=np.median(q.test-q.base),W=w,p_value=p))
pd.DataFrame(pool).to_csv(R/'util_pooled_summary_recomputed.csv',index=False)
pd.DataFrame(tests).to_csv(R/'util_pooled_stats_recomputed.csv',index=False)
summ=pd.DataFrame(cross);summ.to_csv(R/'util_crossgeom_recomputed.csv',index=False)
# Recompute original gate from per-window selected compact flag (4 vs 8 observations).
g=pd.read_csv(R/'util_gated_raw.csv')
rows=[]
for (c,td),x in g.groupby(['constellation','tdoa']):
 ar=np.sqrt(np.mean(x.eall**2)); gr=np.sqrt(np.mean(x.gated_error**2))
 rows.append(dict(constellation=c,tdoa=td,n=len(x),all_rmse=ar,gated_rmse=gr,mean_k=x.k.mean(),rmse_change_pct=(gr/ar-1)*100,measurement_reduction_pct=(1-x.k.mean()/8)*100))
pd.DataFrame(rows).to_csv(R/'util_gated_summary_recomputed.csv',index=False)
# Graphs use line patterns and hatching, no duplicated title.
colors=['#276a9b','#ea8c27','#27905e','#bd4d4e']; ms=methods[1:]; names=['Robust all','Quality-4','Geometry-4','Display proxy-4']
plt.rcParams.update({'font.size':10,'font.family':'DejaVu Sans'})
F.mkdir(exist_ok=True)
for td in [2,3]:
 fig,ax=plt.subplots(figsize=(6,3.7)); x=np.arange(4); w=.19
 for j,(m,nm) in enumerate(zip(ms,names)):
  y=[summ[(summ.constellation==c)&(summ.tdoa==td)&(summ.method==m)].rmse_m.iloc[0] for c in range(1,5)]
  ax.bar(x+(j-1.5)*w,y,w,color=colors[j],edgecolor='black',linewidth=.35,hatch=['','//','..','xx'][j],label=nm)
 ax.set_xticks(x,['C1','C2','C3','C4']);ax.set_ylabel('3D position RMSE (m)');ax.set_xlabel('Anchor constellation');ax.grid(axis='y',alpha=.2);ax.legend(frameon=False,ncol=2,fontsize=8)
 fig.tight_layout();fig.savefig(F/f'util_crossgeom_tdoa{td}_rmse.png',dpi=600);fig.savefig(F/f'util_crossgeom_tdoa{td}_rmse.pdf');plt.close(fig)
 fig,ax=plt.subplots(figsize=(6,3.7))
 for j,(m,nm) in enumerate(zip(ms,names)):
  x=np.sort(df[(df.tdoa==td)&(df.method==m)].error_m); y=np.arange(1,len(x)+1)/len(x)
  ax.plot(x,y,color=colors[j],linestyle=['-','--','-.',':'][j],label=nm,lw=1.6)
 ax.set_xlim(0,4.0 if td==3 else 1.8);ax.set_ylim(0,1);ax.set_xlabel('3D position error (m)');ax.set_ylabel('Empirical CDF');ax.grid(alpha=.2);ax.legend(frameon=False,fontsize=8)
 fig.tight_layout();fig.savefig(F/f'util_pooled_tdoa{td}_cdf.png',dpi=600);fig.savefig(F/f'util_pooled_tdoa{td}_cdf.pdf');plt.close(fig)
