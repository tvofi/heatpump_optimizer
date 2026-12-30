DONE

# brc-claims-last

Result: `handoff-wip/r12-brc-claims-last` at 3d54748ca9ead9f1514d031ef53f163b89a5288a, one commit on 948da55b12ecec673ed78b4488912f4f82f06f70, only `tests/golden/claimed_drift.txt` (56 claim reasons rewritten).
Box: Intel Xeon @ 2.30GHz, x86_64, Python 3.14, numpy 2.5.5, scipy 1.18.1. Main = dfbf802919.

## Checks
- `env_drift.py --all dfbf802919` (GOLDEN_MODE=drift): rc=0, last line `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`; before it `NO UNCLAIMED DRIFT: 57 scenario(s) checked against dfbf802919`.
- `env_drift.py --claims-only a5b4956115`: rc=0, last line `claims hygiene: a5b4956115 ok`.

## Findings (4 of 34dcc0f86c, G of ec9226ade3)
- Every one of the 56 claimed fixtures moves on this box, so no claim name was removed or added.
- The stated figures and directions were wrong where they described moves already in main. All reasons are rewritten from the two captures (`harness/gen.py`, `out/claims_vs_captures.txt`).
- `coord_*`: the indoor spread stays 5.46; the system-water sensor goes 0.0 -> 14.99 and ranks first. `coord_two_zone`: 8.14 -> 8.12.
- `cool_rainy_summer` moves 448 leaves, not one slab temperature.
- `valve_storage_low_target`: shape only, no value.
- `direct_flow_carnot` moves and is not claimed: its may-drift entry covers it (no judged key moves).
- The reasons name R12-ONE-ENGINE for the plan movers. That attribution is not isolated per fixture: only the whole batch against main was measured.
- `claims-for: 11.3.5` equals VERSION; no fixture recorded; no fixture both claimed and may-drift. `card_claimed_drift.txt` is untouched; the card's only change against main is one comment line, and the card drift script was not run.
- Path scan of the pushed diff: 0.
