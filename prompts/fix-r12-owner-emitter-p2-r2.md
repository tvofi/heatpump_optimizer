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
HPO_SEAT_KEY: role=fixer group=r12-owner-emitter-p2-r2 model=pro
- Role/Topic: `fixer` / `r12-owner-emitter-p2-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-emitter-p2-r2`, `refs/heads/handoff-body/r12-owner-emitter-p2-r2`

---

# Fixer Task: R12-OWNER-EMITTER-P2 (r2 — fix 4 review blockers + rebase on Batch H)

Base: `origin/fix/r12-batch-h-v1131` (PR #4951 head `b3c1a23cc556`) merged with `origin/main` (`5058e9d1086f`).
Prior head: `refs/heads/handoff/r12-owner-emitter-p2` (`018d0628c6ea`).
Independent review returned `Fix review: revise 018d0628c6ea` with 4 blockers (plus 1 real note):

1. **B1 (logic bug — `still_fans` leak)**:
   - `still_fans` is published live onto `ctx._thermal_params` (`coordinator.py:5872`) and only cleared for planning (`5457`), leaking into `_command_valve_target` (`6712`) and `flow_lift.curve_supply_temp` (`989`, `thermal_model.py:3076`, `flow_lift.py:124,391-413`, where `nameplate=True` only clears `emitter_evidence=0.0`, not `still_fans=()`).
   - Repro: two-zone `upper=fan_convectors/lower=floor` at `-10 C` jumps `flow_target_for_indoor(21,-10)` and `curve_supply_temp` from `29.93 C` to `45.81 C` (`+15.87 K`) when fan reads off; single-zone `house=fan_convectors` gives `valve_ua=0.0 -> curve_supply_temp=4650021.0 C` -> `FlowCurveBias.observe` clamps to `-15.0 K`.
   - Fix: keep `still_fans` isolated from live actuation / curve-supply / bias-learning paths (or clear `still_fans=()` wherever nameplate/live curve target is computed) and add regression tests for both 2-zone and 1-zone fan convectors!
2. **B2 (physics bug — shared zone mass split)**:
   - `valve_store.py:231,1229` (`direct_limits` and `direct_two_zone_excess`) give each circuit sharing a zone mass the FULL zone mass instead of splitting it across circuits heating the same node.
   - Repro: `mass=0.2 kWh/K, ua=1.8, ceiling=40.0 C, dt=0.5 h`: 2-circuit same-zone `[radiators, fan_convectors]` overshoots to `T_after=45.0 C` (`+5.0 K` past ceiling) while 1-circuit clamps at `40.0 C`.
   - Fix: split shared zone mass properly across circuits heating the same node, with failing-first test + null control.
3. **Also fix review note (`optimizer.py:3504` `slab_settlement_caps`)**: multiply by `slab_parts(house)[slab.zone]` for mixed zones (`[floor, radiators]`) so `slab_settlement_caps` matches `_held_zones`, and clear `_slabs_c`/`_drawn_kw` in `emitter_evidence.py:166` (`_clear`).
4. **B3 (mutation pins)**: `mutation_table.py --scope changed` had 279 added unpinned sites (`emitters.py` 109, `valve_store.py` 69, etc.). Pin/kill added sites via targeted tests so `tests/mutation_table.py --scope changed --max 0` passes (or leave only genuinely equivalent/pinned sites documented).
5. **B4 (merge cleanly onto `origin/fix/r12-batch-h-v1131` + `origin/main`)**: resolve `coordinator.py`, `store.py` (`store_schema.py`), `tests/structure_budgets.json` (zero budget raises!), and `tests/closures_recorded/*`. Keep `coord_footprint` <= base (do NOT worsen `archscore`).

Push result to `refs/heads/handoff/r12-owner-emitter-p2-r2` + PR body to `refs/heads/handoff-body/r12-owner-emitter-p2-r2`. Do NOT open a GitHub PR.
