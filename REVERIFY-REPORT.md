# Round 12 Intake Re-verification: `R12V-D0-1`

- Baseline: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Counts: `STILL_OPEN=1`, `FIXED=0`, `HARNESS_BROKEN=0`
- Harness refs: `r12pre/find/D0-k1` (`c12ce5ac45c6a4c09a6e64a551ad604999b19bc0`), `r12pre/find/D0-k2` (`86c492e5df4a8241014c843136c68730434f3a42`) (`dev/audit/rounds/round12/D0/` is absent from baseline tree)

| Issue | Dim | Severity | Finding IDs | Status | Key Baseline Measurement | Perturbation & Null Control |
|---|---|---|---|---|---|---|
| #4713 | D0 | low | D0-k1-1,D0-k2-1 | `STILL_OPEN` | `shipj.py`: `winter_moderate/twozone-dhw-24h` `J=106.856303` (`bill=85.7678`, `step0=1.4128`), `winter_extreme/twozone-dhw-24h` `J=131.359434`, `coord_two_zone/winter_moderate` `J=71.945885`; `mpc.py` (`d1/R8`, `manual-valve-buffer/24h`): `realised_gap_pct=1.2529483469616072` (`Jr_day1` `84.9319314790138` -> `83.86777824750493`, `energy_sek` `58.589200898819016` -> `52.66789154346222`, `deficit_delta=0.0`, `starts_delta=1`); `race.py`: `0.7249674399609201 pct` (`best=warm`) | `startset.patch` (0.75x headroom / upper bound): `winter_moderate/twozone-dhw-24h` `J=106.021341` (`bill=92.4041`, `step0=1.5237`, `+0.781386%`), `winter_extreme/twozone-dhw-24h` `J=130.876645` (`+0.367533%`), `coord_two_zone/winter_moderate` `J=71.610675` (`+0.465920%`), flat nulls unchanged (`108.459112`, `76.363639`); `mpc.py` `RACE_SEEDS_OFF=1`: `0.0 pct`; `mpc.py --price flat`: `0.3563155590088308 pct` (`realised_energy_gap_sek=-0.4991888478244846`); `race.py`: `RACE_SEEDS_OFF=1` `5.5681363847765974e-05 pct`, `--price flat` `0.001646118655006109 pct`, `HPO_LADDER_ADD=0.8` `0.00021323520361295502 pct` |

## Detail

- `custom_components/heatpump_optimizer/optimizer.py` has no diff between `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` and `3b7bae2f984dbdc4b29666e326816db30af4c2ce` in `_space_only_starts` (`:2251`), `_dhw_space_starts` (`:2297`), `_LOW_ENERGY_START_FRACTION` (`:1381`), or `_DEEP_LOW_ENERGY_START_FRACTION` (`:1411`).
- `mpc.py` CPU times (1 BLAS thread): baseline `779.31s`, `RACE_SEEDS_OFF=1` `610.02s`, `--price flat` `847.08s`.
