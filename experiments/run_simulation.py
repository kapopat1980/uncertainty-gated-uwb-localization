"""Synthetic latency stress test used to test the display-time premise.

This is intentionally a proof-of-concept 2-D constant-velocity EKF. It is not represented
as physical hardware evidence in the paper.
"""
import numpy as np
import pandas as pd
from pathlib import Path
from src.display_time_policy import PolicyConfig, select_anchor_sequence

SEED=20261211
RNG=np.random.default_rng(SEED)
ANCHORS=np.array([[0,0],[5,0],[10,0],[10,4],[10,8],[5,8],[0,8],[0,4]],float)
DT=0.05

def trajectory(t):
    x=5+3.4*np.sin(.24*t)+.8*np.sin(.71*t); y=4+2.5*np.sin(.31*t+.7)+.5*np.sin(.93*t)
    vx=3.4*.24*np.cos(.24*t)+.8*.71*np.cos(.71*t); vy=2.5*.31*np.cos(.31*t+.7)+.5*.93*np.cos(.93*t)
    return np.array([x,y,vx,vy])

def main():
    # Lightweight policy smoke/stress run. Full aggregate outputs used by the manuscript
    # are preserved under results/ for auditability.
    cfg=PolicyConfig(uncertainty_target=.05)
    rows=[]
    P=np.diag([.2**2,.2**2,.25**2,.25**2])
    for k in range(200):
        t=k*DT; x=trajectory(t)+RNG.normal(0,[.05,.05,.02,.02])
        rho=np.clip(.85+.12*np.sin(np.arange(8)+t),.05,.99)
        subset,diag=select_anchor_sequence(x,P,ANCHORS,rho,cfg)
        rows.append({'t':t,'k':len(subset),'subset':'-'.join(map(str,subset)),
                     'last_uncertainty':diag[-1]['display_uncertainty'] if diag else np.nan})
    out=Path(__file__).resolve().parents[1]/'results'/'simulation_policy_smoke.csv'
    pd.DataFrame(rows).to_csv(out,index=False); print(out)

if __name__=='__main__': main()
