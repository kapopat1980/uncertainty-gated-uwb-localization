# Reproducibility notes

## Evidence labels

- **Physical measurements:** UTIL replay evaluation across four surveyed anchor constellations.
- **Synthetic:** latency stress tests used to test the display-time premise.
- **Not measured:** active radio latency/energy savings and end-to-end smartphone/headset rendering latency.

## Important negative result

A held-out uncertainty gate calibrated on Constellation 1 did not transfer safely to every geometry. In particular, the submitted manuscript reports a Constellation 2/TDoA2 case where measurement use was reduced while RMSE increased materially. This result motivates calibration-aware gating and robust fallback.

## Dataset redistribution

Do not commit the original UTIL dataset to this repository. Obtain it from the official source and follow its terms.
