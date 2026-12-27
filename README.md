# Uncertainty-Gated Adaptive Multi-Anchor UWB Localization for Latency-Critical Mobile Systems

**Journal:** Wireless Networks (Springer Nature)

**Online Resource 1 (ESM_1.zip):** Reproducibility package containing derived localisation errors, gate diagnostics, simulation outputs and analysis scripts.

Kalpesh Popat and Divyakant Meva, Faculty of Computer Applications, Marwadi University, Rajkot, Gujarat, India. Corresponding author: Kalpesh Popat (kapopat@gmail.com).

This revised reproducibility package accompanies the corrected manuscript. It contains **derived per-window localisation errors**, not the original UTIL radio dataset. It permits recalculation of the reported physical-replay summary statistics and plots, execution of the new temporal gate holdout analysis, and execution of a controlled 2D simulation, and paired bootstrap uncertainty analyses. It does not reproduce the original raw-radio positioning pipeline end-to-end or measure actual device latency. The package is not the complete hardware implementation of Algorithm 1.

## Installation and reproduction

From the extracted repository root, create a virtual environment and run:

```bash
pip install -r requirements.txt
python experiments/recompute_tables.py
python experiments/plot_window_coverage.py
python experiments/gate_holdout.py
python experiments/sim_revised.py
python experiments/bootstrap_uncertainty.py
```

- `recompute_tables.py` recalculates pooled/cross-geometry RMSE, percentiles, window-level Wilcoxon tests and the frozen gate statistics from the derived rows. It redraws the four empirical CDF/RMSE graphs as PNG (600 dpi) and vector PDF. Figure 1 is reproduced by plot_window_coverage.py, which counts the actual evaluated raw-derived rows once per window. Plots show pooled CDFs up to 1.8 m and 4.0 m; full tail percentiles remain in the tables.
- `gate_holdout.py` trains thresholds on the chronological calibration prefix of each geometry/mode/trajectory, leaves a buffer, then evaluates the suffix; threshold selection uses calibration labels; the saved diagnostics and earlier per-file sign/reliability preprocessing may use full-file information. This is a retrospective temporal holdout, not an unseen-geometry evaluation.
- `sim_revised.py` runs 400 matched independent 2D epochs per range delay per policy (5, 15, 30 ms; 3,600 rows). Seed 20261219. Utilities rounded to 12 decimal places for stable numerical ties; the lowest anchor ID is used for ties. Python 3.12.16 and the pinned dependency versions were tested. The former synthetic summary is not relied on in the revised paper because the original detailed synthetic output could not be recovered. The new simulation models delay and robust EKF updates, not a deployed mobile AR device.
- `bootstrap_uncertainty.py` runs a geometry-stratified cluster bootstrap on the physical trials (12 trial clusters per mode, 10,000 replicates) and matched-epoch bootstrap on the simulation (400 epochs per delay, 10,000 replicates). The CSVs provide descriptive percentile intervals; the limited trial count and single dataset are not external validation.

## Evidence boundaries

The original 4,599-window physical replay and 757-window gate experiment (294 from calibration geometry C1, 463 from other geometries) are preserved as derived error records and aggregate CSVs. The new local-gate holdout contains 374 evaluation windows and 295 calibration windows (88 excluded buffer windows). Four of eight geometry/mode groups meet both 5% error tolerances. The remaining groups demonstrate why calibration is not a safety guarantee. The exact original solver/preprocessing scripts are not archived in this package; ground-truth-based sign choice and offline reliability estimates limit prospective interpretation. The full proposed active UWB–VIO scheduler and hardware fallback remain future work.

The original UTIL dataset is not redistributed; obtain it from https://utiasdsl.github.io/util-uwb-dataset/ (Zhao et al., DOI https://doi.org/10.1177/02783649241230640). Raw-like CSVs here contain only the derived error/diagnostic rows; absolute reference and estimated positions are excluded.

