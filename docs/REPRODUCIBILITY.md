# Reproduction and limitations

Install the pinned requirements (tested Python 3.12.16). Run in order: recompute_tables.py, plot_window_coverage.py, gate_holdout.py, sim_revised.py, bootstrap_uncertainty.py.

All physical table metrics and derived window errors are unchanged. The revised synthetic results reflect the explicitly rounded utility tie-breaking rule. The bootstrap adds descriptive uncertainty intervals without treating repeated physical windows as independent. Figure 1 now shows the exact per-constellation evaluation-window distribution calculated from the derived errors; it does not depend on missing survey coordinates.

Derived errors permit aggregate reproduction, not end-to-end raw-radio positioning. No measured mobile-AR latency or energy claims are supported. The original dataset is available through Zhao et al. (2024).
