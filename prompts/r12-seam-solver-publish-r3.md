## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-seam-solver-publish-r3 model=pro
- Role/Topic: `fixer` / `r12-seam-solver-publish-r3`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4807`
- Target base/head SHA: `872e317d56205b34a7a5863fa8ef2a3a550db58f`
- Expected return ref(s): `refs/heads/handoff/r12-seam-solver-publish-r3`, `refs/heads/handoff-body/r12-seam-solver-publish-r3`

---

Round-3 fixer for critical-path PR #4807 (`fix/r12-seam-solver-publish`, `R12-SEAM-solver-publish`).
Resume directly from R2 head `872e317d56205b34a7a5863fa8ef2a3a550db58f` (base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`).

## Single Blocking Finding (R2 verdict `probe/rev-4807-872e317d`)
`regression`: `custom_components/heatpump_optimizer/optimizer.py:6406` (`_deferred_energy_cost`) and `optimizer.py:6642` (`_stored_thermal_energy`).
- R2 widened the buffer-tank guards at `optimizer.py:6402` and `:6640` to `mixing_valve.buffer_modelled(p.two_zone_enabled, p.mixing_valve_mode)`, but left the paired combi-store exclusion at `:6406` and `:6642` as `if include_dhw and not (p.dhw_store.combi and p.two_zone_enabled):`.
- On any single-zone throttling combi install (`two_zone_enabled=False`, `mixing_valve_mode` in `manual`/`smart_read`/`smart_write`, `buffer_tank_volume >= BUFFER_STORE_MIN_VOLUME`, `dhw_enabled=True`, `dhw_combi_tank_enabled=True`), this double-counts the combi store as both `buffer` and `dhw` (2.0x `stored_gap` and `deferred_cost`).

## Required Fix
1. Replace `and p.two_zone_enabled` at `optimizer.py:6406` and `optimizer.py:6642` with `and mixing_valve.buffer_modelled(p.two_zone_enabled, p.mixing_valve_mode)`.
2. Add a single-zone valved combi assertion in `tests/features_plan.py` checking parity with `two_zone_enabled=True` (no 2.0x double-count) plus mutation proof killing reverting either line back to `p.two_zone_enabled`.
3. Re-run `tests/features_plan.py`, `tests/structure.py`, `tests/closure.py no-copies`, and `python3 tools/pr/mutation_table.py --pin-killed` if any pin moved.
4. Keep every other R2 change intact; do not edit `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`; no absolute host home paths.
5. Push code to `refs/heads/handoff/r12-seam-solver-publish-r3` and updated PR body to `refs/heads/handoff-body/r12-seam-solver-publish-r3`. Push no PR.
