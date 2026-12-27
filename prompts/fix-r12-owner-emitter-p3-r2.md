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
HPO_SEAT_KEY: role=fixer group=r12-owner-emitter-p3 model=pro
- Role/Topic: `fixer` / `r12-owner-emitter-p3`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-emitter-p3`, `refs/heads/handoff-body/r12-owner-emitter-p3`

---

# Cloud Fixer: R12-OWNER-EMITTER-P3 (Revise Round 2 — 6 Review Blockers)

You are repairing `R12-OWNER-EMITTER-P3` after adversarial review verdict `Fix review: revise 24f537da9b7d00aa6c84a7088df56c5ee0304bdb` (`refs/heads/probe/pre-owner-emitter-p3-24f537da-local`, SHA `15184beb09d2825dd99d949f989dd118c8d77e86`).

## Base & Target
- Fetch `origin/handoff/r12-owner-emitter-p3` (`24f537da9b7d00aa6c84a7088df56c5ee0304bdb`) and `origin/probe/pre-owner-emitter-p3-24f537da-local` (`15184beb09d2825dd99d949f989dd118c8d77e86`) to read the full verdict.
- Branch from `24f537da9b7d00aa6c84a7088df56c5ee0304bdb`.
- Push updated code to `refs/heads/handoff/r12-owner-emitter-p3` and updated body to `refs/heads/handoff-body/r12-owner-emitter-p3` (via `tools/audit/seat/body_push.sh`).

## Fix ALL 6 Blockers (failing test first + mutation proof for each)
1. `emitter_learning.py:210` & `emitters.py:628`: `nzone` `ua_share` was treated as kW/K instead of `p.heat_loss_coefficient * g.ua_share / total_loss` (`ua_share=1.0,1.0`, `loss=0.18` gave `g0=1.0198` vs `0.0918` expected, 11.11x off). Fix the unit conversion and add a failing-first test + null control.
2. `valve_store.py:287`: missing floor-kind guard on `FLOOR_FLOW_MAX_C=45.0` (carried P2 `part-3-guard`): `rad/rad` with `valve_flow_written=True` and `pump_max_outlet_c=65.0` was capped at `45.000` at -15C instead of `55.0` (`has_floor=False`). Guard by `has_floor` and pin both `rad/rad` and `floor` cases.
3. `zone_learning.py:197-204` & `emitters.py:623-635`: fractional calling share ignored in `zone_conductances` when `emitter_output` is set (`calls=(0.5,0.0)` stayed flat instead of scaling by open part). Fix and pin.
4. `valve_store.py:1589-1595`: `observe_valve_shift` reads cached state room temps without checking `reader.read(...).ok` (unavailable indoor sensor with `state.room_temperature=19.0` sets `shift=17.995` instead of `0.0/None`). Check `.ok` and pin.
5. `emitter_learning.py:317`: `_nzone_vectors` returns `rooms=()` when `GroupWatch.read` is empty, causing `IndexError` in `_carry_slabs` (and downstream indexers). Guard cleanly and pin.
6. `emitters.py:478` & `emitter_learning.py:350`: `emitter_output` bypasses `evidence_stay(p)` (including `emitters_unanswered`) and lacks a cooling-mode gate in `_cycle_stop_and_refused` / `_async_learn_emitters`. Enforce `evidence_stay` and cooling gate and pin.

## Verification
- Run `tests/features_cycle.py`, `tests/features_surface.py`, `tests/features_model.py`, `tests/features_freeze.py --check`, `dev/audit/harnesses/r12_emitter_coverage.py --repo .`, `tests/structure.py`, `ref_privacy.py`, `tmp_paths.py`, and `mutant_run.py` on every changed line.
- Never touch `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or raise `*_budgets.json`. Plain English only.
