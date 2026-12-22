# D14-s2 (Round 12)

- Seat: `D14-s2` (recurring bug classes)
- Baseline: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Round-12 delta (`W`): 496 paths from `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`
- Report: `dev/audit/rounds/round12/D14/s2/REPORT.md` (`REPORT.json`, 7 files in `findings/`, 8 standalone harnesses)

## Counts

- Findings (all in `W`, all executed with `--null` and `--perturb`): **7** (6 `medium`, 1 `low`; 6 `bug`, 1 `hygiene`)
  - `D14-s2-01` (`I1`, `D14.M3`, medium, bug): `GUARD_OFF` UTF-8 byte slice on `str` breaks `scenario_offer.py:342` (`1 -> 0`)
  - `D14-s2-02` (`N-step-grid`, `D14.M3`, medium, bug): misses `on_entity_grid` (`2 -> 1`, lambda break on `coordinator.py:10583`), broken `--perturb-write`/`--perturb-freq`, silent `step_grid` failure, bare-name overwrite
  - `D14-s2-03` (`P11`, `D14.M3`, medium, bug): misses `delivers_to()` (`3 -> 0`, total flagged `23 -> 20`) and accepts post-write `"unavailable"` log string
  - `D14-s2-04` (`N-uncleared-issue`, `D14.M3`, medium, bug): misses `AnnAssign` and `module.CONST` (`1 -> 0`, total seams `11 -> 10`)
  - `D14-s2-05` (`I3`, `D14.M5`, medium, bug): 3 `gate_self_test=false` classes have no workflow running `class_ratchet.py --self-test` (`3 -> 0`)
  - `D14-s2-06` (`N-solve-recompute`, `D14.M3`, low, hygiene): `bugclasses.json` claims `stress.py` runs on every PR while `run.sh` skips it on `pull_request` (`1 -> 0`)
  - `D14-s2-07` (`P1`, `D14.M3`, medium, bug): `ChargeOffset.observe()` accepts diffs > `FLOW_SUPPLY_MAX_C` (75 K), wiping prior samples on reload (`5 -> 0`)
- Non-findings / passing checks: **17**
- Leads: **2**
- Coverage:
  - `D14.M1`: 86/86 examined
  - `D14.M2`: 49/49 examined (`C1`, `C2` noted for open-axis items)
  - `D14.M3`: 34/49 examined, 15 `not_reached` (`C14`, `C15`, `C19` examined)
  - `D14.M4`: 34/49 examined, 15 `not_reached` (`C36`, `C37`, `C41` examined)
  - `D14.M5`: 86/86 examined
- Privacy scan: 0 hits
