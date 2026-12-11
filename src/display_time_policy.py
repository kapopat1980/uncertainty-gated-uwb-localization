"""Display-time-aware anchor acquisition policy.

Research prototype accompanying Popat & Meva (2026). The policy is estimator-agnostic:
callers provide state/covariance, anchor geometry, reliability estimates, and latency costs.
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np

@dataclass
class PolicyConfig:
    min_anchors: int = 3
    max_anchors: int = 7
    min_value: float = 0.20
    uncertainty_target: float = 0.05
    range_latency_s: float = 0.010
    fusion_latency_s: float = 0.0005
    fixed_display_latency_s: float = 0.016
    nlos_bias_scale_m: float = 0.35
    sigma_los_m: float = 0.06
    lambda_energy: float = 0.0
    lambda_compute: float = 0.0
    switch_penalty: float = 0.0


def cv_transition(dt: float) -> np.ndarray:
    return np.array([[1,0,dt,0],[0,1,0,dt],[0,0,1,0],[0,0,0,1]], float)


def range_jacobian(state: np.ndarray, anchor: np.ndarray) -> np.ndarray:
    d = state[:2] - anchor[:2]
    r = max(float(np.linalg.norm(d)), 1e-9)
    H = np.zeros((1, state.size)); H[0,0:2] = d/r
    return H


def effective_variance(reliability: float, cfg: PolicyConfig) -> float:
    rho = float(np.clip(reliability, 0.05, 1.0))
    return cfg.sigma_los_m**2/rho + (1.0-rho)*cfg.nlos_bias_scale_m**2


def posterior_covariance(state, prior_cov, anchors, subset, reliabilities, cfg):
    info = np.linalg.inv(prior_cov + np.eye(prior_cov.shape[0])*1e-10)
    for i in subset:
        H = range_jacobian(state, anchors[i])
        info += H.T @ H / effective_variance(reliabilities[i], cfg)
    return np.linalg.inv(info)


def display_covariance(state, prior_cov, anchors, subset, reliabilities, cfg, process_cov_fn=None):
    post = posterior_covariance(state, prior_cov, anchors, subset, reliabilities, cfg)
    tau = len(subset)*(cfg.range_latency_s+cfg.fusion_latency_s)+cfg.fixed_display_latency_s
    F = cv_transition(tau)
    Q = np.zeros_like(post) if process_cov_fn is None else process_cov_fn(tau)
    return F @ post @ F.T + Q, tau


def select_anchor_sequence(state, prior_cov, anchors, reliabilities, cfg=PolicyConfig(), previous_subset=None):
    """Greedy display-time policy with uncertainty-constrained stopping.

    The uncertainty gate is essential: marginal-value stopping alone was falsified by the
    cross-geometry replay experiments reported in the paper. Thresholds require calibration
    for the deployment geometry/reliability regime; a universal threshold is not claimed.
    """
    m=len(anchors); max_k=min(cfg.max_anchors,m); min_k=min(cfg.min_anchors,m)
    remaining=set(range(m)); chosen=[]; diagnostics=[]; prev=set(previous_subset or [])
    current_cov,_=display_covariance(state,prior_cov,anchors,chosen,reliabilities,cfg)
    current_u=float(np.trace(current_cov[:2,:2]))
    while remaining and len(chosen)<max_k:
        candidates=[]
        for i in remaining:
            new=chosen+[i]
            cov,tau=display_covariance(state,prior_cov,anchors,new,reliabilities,cfg)
            u=float(np.trace(cov[:2,:2])); benefit=max(current_u-u,0.0)
            inc=cfg.range_latency_s+cfg.fusion_latency_s
            switch=cfg.switch_penalty*(0.0 if i in prev else 1.0)
            value=float(reliabilities[i])*benefit/(inc+cfg.lambda_energy+cfg.lambda_compute+switch+1e-12)
            candidates.append((value,u,i,tau,benefit))
        candidates.sort(reverse=True)
        value,u,i,tau,benefit=candidates[0]
        # Stop only when both marginal value is small AND display uncertainty is acceptable.
        if len(chosen)>=min_k and value<cfg.min_value and current_u<=cfg.uncertainty_target:
            break
        chosen.append(i); remaining.remove(i); current_u=u
        diagnostics.append({'anchor':i,'marginal_value':value,'benefit':benefit,
                            'display_uncertainty':u,'latency_s':tau})
    return chosen, diagnostics
