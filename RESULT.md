# ciproxy-combi-layered-null-and-eof

VERDICT: FAIL

## Target

- Base (`origin/main` base of branch): `d8f38327b87267b91f14ac81d5583ce166e986e0`
- Head (`refs/heads/handoff/r12-owner-combi-layered`): `c86794fcd91d83cc76ff5f66b7d6b6427775bede`
- Design (`refs/heads/design/r12-owner-combi-layered`, `proto/r4/null.py` and `proto/r4/settings.py`): `dad7d929e6fbe8794882e03f4d0ed72e1da1b932`

## Environment

- CPU: `Intel(R) Xeon(R) CPU @ 2.00GHz` (4 cores, `linux` x86_64)
- Python: `3.14.7`
- NumPy: `2.5.5`
- SciPy: `1.18.1`
- BLAS: `OpenBLAS (Core: Haswell)`

## Part A — 478-install non-combi null control

- Source: `478` active non-combi installs from `tests/plant_cells.py` (992 total cells less 514 combi cells; identical configs on `d8f38327b872` and `c86794fcd91d`), planned with `proto/r4/null.py` and `proto/r4/settings.py` from `dad7d929e6fb` (`climate="winter_mild"`, `price="winter_typical"`, `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, sharded across 4 parallel workers).
- Total rows run: `478` (`base_rows=478`, `head_rows=478`, shard exit codes `[0, 0, 0, 0]` on both base and head)
- Byte-identical digests: `478`
- Differed: `0`
- Missing: `0`

## Part B — EOF test scripts on `c86794fcd91d` (`PYTHONPATH=tests/hastub`, `timeout 1500`)

| Script | Exit (`rc`) | Duration | Result | Summary / Failure |
|---|---|---|---|---|
| `tests/doc_claims.py` | `0` | `1403s` | PASS | `ALL 483 checks PASSED` |
| `tests/entities.py` | `124` | `1500s` | TIMEOUT | Hit 25 min timeout (`1500s`) after `2980` `ok` lines; exact last line reached: `ok   derive_closures.sh writes its own metrics row and hands its child none` (`tests/entities.py:45335` of `53527`) |
| `tests/features.py` | `1` | `1009s` | FAIL | `3427` `ok` lines passed; failed at `tests/features.py:45946` (`_g2_extend_via_full_sim`): `TypeError: ThermalModel.simulate_dhw_only() got an unexpected keyword argument 'exo_kw'` |
| `tests/features_plan.py` | `1` | `1109s` | FAIL | `286` `ok` lines passed; failed at `tests/features_plan.py:6332` (`"combi turned on"`): `TypeError: SwitchContext.__init__() got an unexpected keyword argument 'combi'` |

### Part B failure details

1. `tests/features.py` (`rc=1`, `1009s`):
   - Call path: `tests/features.py:45965` -> `_g2_planning_sim_calls` -> `dhw_planner.py:1063` (`_build_dhw_requirements`) -> `dhw_planner.py:783` (`_dhw_legionella_plan`) -> `dhw_planner.py:570` (`_dhw_legionella_due`) -> `dhw_planner.py:1550` (`_dhw_plan_temps`) -> `thermal_model.py:3286` (`simulate_dhw_only`) -> `tests/features.py:45946` (`_g2_extend_via_full_sim`) -> `tests/features.py:45894` (`_g2_count_sim`)
   - Error: `TypeError: ThermalModel.simulate_dhw_only() got an unexpected keyword argument 'exo_kw'`
2. `tests/features_plan.py` (`rc=1`, `1109s`):
   - Call path: `tests/features_plan.py:6332` (`"combi turned on": _ap_one(later={"combi": True})`) -> `tests/features_plan.py:6318` (`_ds_mod.SwitchContext(**{**base, **ctx, **(later or {})})`)
   - Error: `TypeError: SwitchContext.__init__() got an unexpected keyword argument 'combi'`
3. `tests/entities.py` (`rc=124`, `1500s`):
   - Timed out at the `25 min` (`1500s`) cap under shared-host CPU load (`2980` `ok` lines printed).
   - Last output line reached: `ok   derive_closures.sh writes its own metrics row and hands its child none` (`tests/entities.py:45335`).

## Artifacts

- `null-base.txt`: 478 row digests on `d8f38327b872`
- `null-head.txt`: 478 row digests on `c86794fcd91d`
- `null-diff.txt`: Part A diff summary (`478` identical, `0` differed, `0` missing)
- `doc_claims.log`, `entities.log`, `features.log`, `features_plan.log`: sanitized last 120 lines of each Part B run
