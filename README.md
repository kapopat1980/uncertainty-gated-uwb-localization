# Uncertainty-Gated Multi-Anchor UWB Acquisition

Reproducibility repository for:

**When Is Another Anchor Worth Waiting For? Cross-Geometry Evidence and Uncertainty-Gated Multi-Anchor UWB Acquisition for Mobile Spatial Computing**

**Authors:** Kalpesh Popat and Divyakant Meva  
Faculty of Computer Applications, Marwadi University, Rajkot, Gujarat, India.

## What this repository contains

- `src/display_time_policy.py` - estimator-agnostic display-time acquisition policy with uncertainty-constrained stopping.
- `experiments/run_simulation.py` - lightweight synthetic latency/policy stress test.
- `results/` - processed aggregate tables from the submitted UTIL evaluation and held-out uncertainty-gate experiment.
- `figures/` - publication figures generated from the processed results.
- `data/README.md` - exact UTIL subset used and data-acquisition instructions.
- `docs/` - reproducibility notes and reference audit.

## Scientific scope

The physical-data evidence in the paper is a **replay evaluation** on UTIL. It demonstrates localization/geometry/reliability effects, not measured radio-energy or end-to-end mobile-AR latency savings. The paper explicitly reports that a universal uncertainty threshold calibrated on one geometry does not safely transfer to every geometry. Active UWB-VIO hardware validation is future work.

## Installation

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

## Quick check

```bash
python experiments/run_simulation.py
```

## Reproducing the paper

1. Obtain the official UTIL dataset; see `data/README.md`.
2. Inspect the preserved processed outputs in `results/`.
3. Use `src/display_time_policy.py` to reproduce/extend the uncertainty-gated acquisition policy.
4. The manuscript's physical-data claims should be checked against the aggregate CSVs in `results/`.

The original UTIL data are intentionally not included in GitHub/Zenodo.

## Key reported pooled results

Robust all-measurement localization is the accuracy reference in the submitted study. Pooled RMSE is approximately 0.405 m for TDoA2 and 0.643 m for TDoA3. Compact fixed-four policies can increase tail error. The held-out gate test shows that thresholds calibrated on Constellation 1 do not safely transfer to all geometries.

## Citation

Please cite the journal article when available. Until publication, use `CITATION.cff` and replace the repository/Zenodo placeholders after creating the public records.

## License

Code is released under the MIT License. Dataset files are not covered by this license; follow the original dataset licenses/terms.

## Archival identifiers

- GitHub: https://github.com/kapopat1980/uncertainty-gated-uwb-localization
- Zenodo concept DOI (cite this for the evolving repository): https://doi.org/10.5281/zenodo.25094040
- Zenodo v1.0 DOI: https://doi.org/10.5281/zenodo.25094041
