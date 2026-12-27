"""Descriptive stratified trial-cluster and paired Monte Carlo bootstrap CIs.
Reuses saved derived physical error rows; no inference of independent windows.
Synthetic epochs are matched across policies for each delay.
"""
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[1] / "results"
B=10000
rng=np.random.default_rng(20261219)
df=pd.concat([pd.read_csv(R/f"util_const{c}_real_raw.csv").assign(constellation=c) for c in range(1,5)],ignore_index=True)
df['trial']=df.file.str.extract(r'trial(\d+)').astype(int)
df['sq']=df.error_m**2
out=[]
for td, data in df.groupby('tdoa'):
    wide=data.pivot(index=['constellation','file','window','trial'], columns='method',values='sq').reset_index()
    methods=['all_robust','all_linear','quality4','geom4','proposed4']
    sums=wide.groupby(['constellation','trial'])[methods].sum()
    counts=wide.groupby(['constellation','trial']).size()
    boot_sums=np.zeros((B,len(methods))); boot_counts=np.zeros(B)
    for c in sorted(wide.constellation.unique()):
        a=sums.loc[c].to_numpy(); n=counts.loc[c].to_numpy()
        ix=rng.integers(len(n),size=(B,len(n)))
        boot_sums+=a[ix].sum(axis=1); boot_counts+=n[ix].sum(axis=1)
    rms=np.sqrt(boot_sums/boot_counts[:,None])
    real=np.sqrt(wide[methods].mean().to_numpy())
    for j,method in enumerate(methods[1:],1):
        z=rms[:,j]-rms[:,0]
        l,h=np.quantile(z,[.025,.975])
        out.append(dict(tdoa=int(td),method=method,reference='all_robust',trial_clusters=len(counts),windows=len(wide),replicates=B,rmse_diff_m=real[j]-real[0],ci_low_m=l,ci_high_m=h))
pd.DataFrame(out).to_csv(R/'util_trial_cluster_bootstrap.csv',index=False)
out2=[]
sim=pd.read_csv(R/'revised_simulation_raw.csv')
for delay,data in sim.groupby('delay_ms'):
    wide=data.pivot(index='epoch',columns='policy',values='error_m')**2
    a=wide[['all_robust','quality4','gate']].to_numpy(); n=len(a); ix=rng.integers(n,size=(B,n))
    rs=np.sqrt(a[ix].mean(axis=1)); real=np.sqrt(a.mean(axis=0))
    for j,ref in enumerate(['all_robust','quality4']):
        z=rs[:,2]-rs[:,j];l,h=np.quantile(z,[.025,.975])
        out2.append(dict(delay_ms=delay,method='gate',reference=ref,epochs=n,replicates=B,rmse_diff_m=real[2]-real[j],ci_low_m=l,ci_high_m=h))
pd.DataFrame(out2).to_csv(R/'simulation_paired_bootstrap.csv',index=False)
print(pd.DataFrame(out).round(4).to_string(index=False))
print(pd.DataFrame(out2).round(5).to_string(index=False))
