# R12V-D0-1

Baseline: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
Counts: `STILL_OPEN=1`, `FIXED=0`, `HARNESS_BROKEN=0`

- `#4713` (`D0-k1-1,D0-k2-1`, D0, low): `STILL_OPEN` — `shipj.py` reproduces `winter_moderate/twozone-dhw-24h` `J=106.856303` -> `106.021341` (`+0.781386%`) and `winter_extreme/twozone-dhw-24h` `131.359434` -> `130.876645` (`+0.367533%`) with flat null unchanged (`108.459112`); `mpc.py` (`d1/R8`, `manual-valve-buffer/24h`) reproduces `realised_gap_pct=1.2529483469616072` (`RACE_SEEDS_OFF=1`: `0.0`, `--price flat`: `0.3563155590088308`, `realised_energy_gap_sek`: `5.921309355356797` vs `-0.4991888478244846`).
