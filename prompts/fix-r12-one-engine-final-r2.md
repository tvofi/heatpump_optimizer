## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-one-engine-final-r2 model=pro
- Role/Topic: `fixer` / `r12-one-engine-final-r2`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `eb337096eb5cc7e3a347f41aa70e085d90c6fc7e`
- Expected return ref(s): `refs/heads/handoff/r12-one-engine-final-r2`, `refs/heads/handoff-body/r12-one-engine-final-r2`

---

Fix the single blocker B1 from independent adversarial review of `origin/handoff/r12-one-engine-final` (`eb337096eb5cc7e3a347f41aa70e085d90c6fc7e`, `R12-ONE-ENGINE` Part 4):

Start from `eb337096eb5cc7e3a347f41aa70e085d90c6fc7e` and fix:
1. **B1 (`zone_groups.py`, `sysid.py`, `valve_store.py`)**: Deleting the legacy branches in `sysid._held_equilibrium` and `valve_store.valve_flow_set` dropped `p.slab_heat_transfer_floored` (`1e-6` floor, `thermal_model.py:782-807`). `legacy_zone_groups` passes raw `p.slab_heat_transfer`, and `ThermalParameters.from_config` accepts `slab_heat_transfer=0.0`, producing `inf`/`nan` across all 4 cases (`1z none`, `1z manual`, `2z none`, `2z manual`) in `sysid._held_equilibrium` and `nan` in `valve_store._zone_balance:791` / `settled_floors`.
   - Use `p.slab_heat_transfer_floored` in `legacy_zone_groups` (and guard `k_slab == 0` consistently in `_held_groups`, `_zone_balance`, and `_nzone_steady`), keeping the single floor definition on `ThermalParameters`.
   - Add a failing-first regression test in `tests/` for `slab_heat_transfer=0.0` on 1-zone and 2-zone `_held_equilibrium`, `settled_floors`, and `flow_target_for_indoor`.
2. Also clean up the minor test-clarity notes if quick:
   - `tests/features_model.py:7632` label wording (`_rl_n == [1, 1]`).
   - `tests/physics_metamorphic.py:178` unused `emit_tot`.
3. Run `tests/structure.py` and `tests/finite_boundary.py` plus your new regression test. Push to `origin/handoff/r12-one-engine-final-r2`.
