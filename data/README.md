# Data

The paper uses the public **UTIL UWB TDoA dataset**. The original dataset is **not redistributed** in this repository.

Download the official UTIL release from the dataset authors and preserve its directory structure. The study evaluated:

- Constellation 1: trials 1-6, TDoA2 and TDoA3.
- Constellation 2: trials 1 and 4, TDoA2 and TDoA3.
- Constellation 3: trials 1 and 4, TDoA2 and TDoA3.
- Constellation 4: trials 1 and 4, trajectories 1-3, TDoA2 and TDoA3.
- Official surveyed anchor coordinates for constellations 1-4.

The repository contains processed aggregate outputs used in the manuscript. Raw UTIL CSVs remain governed by the original dataset's terms and should be obtained from the official source.

MARViN and MILUV loaders are included only as future-validation utilities. The submitted paper does **not** claim experiments on those datasets.
