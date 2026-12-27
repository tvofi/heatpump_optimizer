Fix blocker B1 from the independent adversarial review of `eb337096eb5cc7e3a347f41aa70e085d90c6fc7e` (`R12-ONE-ENGINE` Part 4).

`legacy_zone_groups` passed raw `p.slab_heat_transfer` instead of `ThermalParameters.slab_heat_transfer_floored` (`1e-6`), producing `inf`/`nan` across 1-zone and 2-zone `none`/`manual` calls to `sysid._held_equilibrium`, `valve_store.settled_floors`, and `flow_target_for_indoor` when `slab_heat_transfer=0.0`. This change routes both slab specs in `legacy_zone_groups` through `p.slab_heat_transfer_floored` (keeping the single floor definition on `ThermalParameters`), guards `k_slab <= 0` / `ua + k_slab == 0` with `np.divide(..., where=...)` in `sysid._held_groups`, `valve_store._zone_balance`, and `valve_store._nzone_steady` for direct `ZoneGroupSpec` callers, adds failing-first regression coverage in `tests/features_model.py`, clarifies the `direct_limits` label in `tests/features_model.py`, and removes unused `u_u`, `u_l`, duplicate `c_buf`, and unused `emit_tot` in `tests/physics_metamorphic.py`.

## Head

`a955df6c49e4f55da9255b854a5dcb25d1148d24` (base `eb337096eb5cc7e3a347f41aa70e085d90c6fc7e`)

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --diff eb337096eb5cc7e3a347f41aa70e085d90c6fc7e...HEAD --cmd "python3 -c 'import math,sys; from dataclasses import replace; import numpy as np; sys.path.insert(0,\"tests/hastub\"); sys.path.insert(0,\"custom_components\"); from heatpump_optimizer import sysid as _tr_sysid, thermal_model as _hm_tm; s=open(\"tests/features_model.py\").read(); b=s[s.index(\"# B1 regression:\"):s.index(\"sys.exit(R.close(\")]; R=type(\"R\",(),{\"check\":lambda self,l,ok,d=\"\": sys.exit(0 if ok else 1)})(); exec(b,{\"_hm_tm\":_hm_tm,\"_tr_sysid\":_tr_sysid,\"replace\":replace,\"math\":math,\"np\":np,\"R\":R})'"` exited 0 with 0 survivors across all 20 mutants from `--list` (including `LINE_REVERT` on `zone_groups.py` lines 297 and 308, `sysid.py` lines 241 and 247, and `valve_store.py` lines 846 and 847, plus `CMP_BOUND`, `CONST_SWAP`, and `STMT_DEL`).

## Null control

At base `eb337096eb5cc7e3a347f41aa70e085d90c6fc7e`, running the B1 regression block from `tests/features_model.py` failed (`OK=False`) with 17 failing items and 217 `RuntimeWarning`s: `legacy_k` mismatched on all 4 `(tz, mode)` pairs; `_held_equilibrium` returned `inf` or `nan` across all 4 pairs; `settled_floors` returned `(nan, nan, nan, nan)` across all 4 pairs; `flow_target_for_indoor` for `(tz=True, mode=manual)` returned `28.367222963951935` instead of `28.367196323225112`; direct `k_slab=0.0` produced `nan` in `_zone_balance` and `_nzone_steady` at `ua=0.0`, `inf` in 1-zone `_held_groups`, and `nan` in 2-zone `_held_groups`. At `a955df6c49e4f55da9255b854a5dcb25d1148d24`, the same block printed `PASS ... bad=[] warns=[]`.

## Figures

- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`module_excess_loc 18870 <= 18870`, all 25 budget metrics `ok`)
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`: `ALL 165 FINITE BOUNDARY CHECKS PASSED` (exit 0)
- `PYTHONPATH=tests/hastub python3 tests/physics_metamorphic.py`: `ALL 38 PHYSICS METAMORPHIC ORACLES PASSED` (exit 0)
- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: `ALL 94 FEATURE CHECKS (CYCLE SEAM) PASSED` (exit 0, including `R9-P3` single-floor source census)
- `python3 tools/audit/archscore/score.py --diff eb337096eb5cc7e3a347f41aa70e085d90c6fc7e HEAD`: `Architecture score: dS +0.0000 NULL`
- `python3 tools/audit/seat/mutant_run.py --diff eb337096eb5cc7e3a347f41aa70e085d90c6fc7e...HEAD --list | wc -l`: `20`
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref handoff/r12-one-engine-final-r2 --commits HEAD --over eb337096eb5cc7e3a347f41aa70e085d90c6fc7e --strict`: `PRIVACY_OK` (exit 0)
- `python3 tests/closure.py select --diff eb337096eb5cc7e3a347f41aa70e085d90c6fc7e`: `MODE: SCOPED -- 38 script(s) run, 6 scoped out.`

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
