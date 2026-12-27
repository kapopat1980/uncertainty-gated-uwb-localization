"""Retrospective geometry-specific calibrated gate on saved replay windows.
No test labels used in threshold selection. This is not a live scheduler or unseen-geometry transfer test.
"""
from pathlib import Path
import itertools, pandas as pd, numpy as np
root=Path(__file__).resolve().parent
def rmse(x): return np.sqrt(np.mean(np.asarray(x)**2))
def p95(x): return np.quantile(x,.95)
def gate(d,g,r,c):
    return (d.gdop<=g)&(d.rms<=r)&(d.cond<=c)&(d.meanrel>=.15)
def eval_gate(d,compact):
    e=np.where(compact,d.e4,d.eall)
    return rmse(e),p95(e),float(np.mean(compact)*50)
def main(raw,results):
    d=pd.read_csv(raw)
    rows=[]; pred=[]
    for (const,td),group in d.groupby(['constellation','tdoa']):
        # Per trajectory chronological 40% calibration, 10% gap, 50% evaluation.
        # Entire gate grid and risk margin specified before looking at holdout outcomes.
        a=[]; b=[]
        for _,file in group.groupby('file'):
            file=file.sort_values('window'); n=len(file)
            a.append(file.iloc[:int(.4*n)]); b.append(file.iloc[int(np.ceil(.5*n)):])
        train=pd.concat(a); test=pd.concat(b)
        base_r=rmse(train.eall); base_p=p95(train.eall)
        # Deterministic, finite grid, including the all-robust fallback.
        opt=((0.,0.,0.),0.,base_r,base_p)
        for g,r,c in itertools.product([1.2,1.5,2.,3.,4.],[.02,.04,.06,.08,.12],[8.,15.,25.,50.,100.]):
            cr,cp,save=eval_gate(train,gate(train,g,r,c))
            if cr<=1.05*base_r and cp<=1.05*base_p:
                if (save,-cr,-cp)>(opt[1],-opt[2],-opt[3]): opt=((g,r,c),save,cr,cp)
        g,r,c=opt[0]
        compact=gate(test,g,r,c)
        frozen=test.compact.astype(bool)
        old_rm,old_p,old_save=eval_gate(test,frozen)
        new_rm,new_p,new_save=eval_gate(test,compact)
        old_all=rmse(test.eall); all_p=p95(test.eall)
        rows.append(dict(constellation=const,tdoa=td,calibration_n=len(train),holdout_n=len(test),gdop_thr=g,rms_thr=r,cond_thr=c,all_rmse=old_all,frozen_rmse=old_rm,local_rmse=new_rm,all_p95=all_p,frozen_p95=old_p,local_p95=new_p,frozen_reduction_pct=old_save,local_reduction_pct=new_save,local_rmse_change_pct=(new_rm/old_all-1)*100,local_p95_change_pct=(new_p/all_p-1)*100))
        test=test.copy(); test['local_compact']=compact.astype(int);test['local_error']=np.where(compact,test.e4,test.eall);pred.append(test)
    results.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(rows).to_csv(results/'util_local_gate_holdout_summary.csv',index=False)
    pd.concat(pred).to_csv(results/'util_local_gate_holdout_predictions.csv',index=False)
    print(pd.DataFrame(rows).round(3).to_string(index=False))
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,default=root.parent/'results'/'util_gated_raw.csv');p.add_argument('--out',type=Path,default=root.parent/'results');a=p.parse_args();main(a.raw,a.out)
