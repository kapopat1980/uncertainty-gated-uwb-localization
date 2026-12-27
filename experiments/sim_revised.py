"""Controlled synthetic 2D, independent decision epochs; no claim of measured device latency."""
import numpy as np,pandas as pd
from pathlib import Path
import argparse
SEED=20261219; N=400
A=np.array([[0,0],[5,0],[10,0],[10,4],[10,8],[5,8],[0,8],[0,4]],float)
def F(dt):return np.array([[1,0,dt,0],[0,1,0,dt],[0,0,1,0],[0,0,0,1]],float)
def prop(x,P,dt):
    f=F(dt); q=.12**2*np.array([[dt**3/3,0,dt**2/2,0],[0,dt**3/3,0,dt**2/2],[dt**2/2,0,dt,0],[0,dt**2/2,0,dt]])
    return f@x,f@P@f.T+q
def var(rho):return .06**2/max(rho,.05)+(1-rho)*.35**2
def h(x,i):
    d=x[:2]-A[i];a=np.linalg.norm(d); return max(a,1e-8),np.r_[d/max(a,1e-8),0.,0.][None,:]
def update(x,P,i,rho,z=None):
    r,H=h(x,i);R=var(rho); v=float((H@P@H.T).item()+R); K=(P@H.T)/v
    if z is not None: x=x+K[:,0]*np.clip(z-r,-2.5*np.sqrt(v),2.5*np.sqrt(v))
    M=np.eye(4)-K@H;return x,M@P@M.T+R*(K@K.T)
def u(x,P):return np.trace(prop(x,P,.016)[1][:2,:2])
def run():
    rng=np.random.default_rng(SEED);rows=[]
    for n in range(N):
        true=np.r_[rng.uniform([1,1],[9,7]),rng.normal(0,1.2,2)]
        P0=np.diag([.25**2,.25**2,.40**2,.40**2]); prior=true+rng.multivariate_normal(np.zeros(4),P0)
        blocked=rng.random(8)<.30
        biases=np.where(blocked,rng.uniform(.15,.8,8),0.)
        noise=rng.normal(0,.06,8)
        rho=np.clip(np.where(blocked,.35,.87)+rng.normal(0,.16,8),.05,1.)
        for delay_ms in [5,15,30]:
            dt=delay_ms/1000+.0005
            for policy in ['all_robust','quality4','gate']:
                x=prior.copy(); P=P0.copy(); t=0.; S=[]; rem=set(range(8)); target=.025; threshold=.20; budget=8*dt; degraded=False
                while rem and t+dt<=budget+1e-12:
                    if policy=='all_robust':i=min(rem)
                    elif policy=='quality4':
                        if len(S)==4:break
                        i=max(rem,key=lambda j:(rho[j],-j))
                    else:
                        cur=u(x,P);xp,Pp=prop(x,P,dt)
                        cand=[]
                        for j in rem:
                            _,Pu=update(xp,Pp,j,rho[j]);v=rho[j]*max(cur-u(xp,Pu),0)/dt
                            cand.append((round(v, 12), -j, j))  # stable numerical tie: prefer the lowest anchor ID
                        best,_,i=max(cand)
                        if len(S)>=4 and cur<=target and best<threshold:break
                        # If no positive gain but confidence target is unmet, use robust remaining measurements as fallback.
                    x,P=prop(x,P,dt);t+=dt
                    actual=F(t)@true; z=np.linalg.norm(actual[:2]-A[i])+noise[i]+biases[i]
                    x,P=update(x,P,i,rho[i],z);S.append(i);rem.remove(i)
                degraded=bool(u(x,P)>target)
                x,P=prop(x,P,.016);td=t+.016
                err=np.linalg.norm(x[:2]-(F(td)@true)[:2])
                rows.append(dict(epoch=n,delay_ms=delay_ms,policy=policy,k=len(S),latency_ms=1000*td,error_m=err,display_trace_m2=np.trace(P[:2,:2]),target_unmet=int(degraded)))
    d=pd.DataFrame(rows)
    s=d.groupby(['delay_ms','policy']).agg(n=('error_m','size'),rmse_m=('error_m',lambda x:np.sqrt(np.mean(x*x))),p95_m=('error_m',lambda x:np.quantile(x,.95)),mean_k=('k','mean'),mean_latency_ms=('latency_ms','mean'),target_unmet_pct=('target_unmet',lambda x:100*x.mean())).reset_index()
    return d,s
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=Path(__file__).resolve().parents[1]/'results');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);d,s=run();d.to_csv(a.out/'revised_simulation_raw.csv',index=False);s.to_csv(a.out/'revised_simulation_summary.csv',index=False);print(s.round(4).to_string(index=False))
