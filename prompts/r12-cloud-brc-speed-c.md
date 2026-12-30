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
HPO_SEAT_KEY: role=fixer group=r12-cloud-brc-speed-c model=inherit
- Role/Topic: `fixer` / `r12-cloud-brc-speed-c`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `f24cf262ab6f829b5e3bc269699020f3df1e315d`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-brc-speed-c`

---

Investigate and (if a clean general rule exists) cure the Batch R + Combi **Item C** evaluation-count/CPU slowdown on `shoulder/1z/space` and `flat/1z/dhw` starting from `refs/heads/handoff-wip/r12-brc-ckpt2` (`f24cf262ab6f829b5e3bc269699020f3df1e315d`), compared against baseline `2ac50c3b08`!

## Background (measured on 11 repeats on one Xeon box in `origin/probe/pre-t-measure-brc-three-limits`)
- `shoulder/1z/space`: `1.94x` CPU time of `2ac50c3b08` (`898` evals vs `536` = `1.68x` more evals, `1.17x` ms/eval); ratio median `39.4` vs limit `37.1`; cost `5.730762` vs `5.730862` (virtually identical!).
- `flat/1z/dhw`: `1.45x` CPU time of `2ac50c3b08` (`1032` evals vs `850` = `1.21x` more evals, `1.09x` ms/eval); ratio median `54.4` vs limit `49.4`; cost `91.3816` vs `91.3928` (virtually identical!).
- `light_new/winter`: already over `55.0` on `2ac50c3b08` (`60.0`) and `main` (`64.4`) — NOT ours, do NOT touch `tests/stress_budgets.json`!
- Profile on `22fe976d3a` (`origin/probe/pre-t-measure-brc-three-limits:out/prof-head.txt` vs `out/prof-old.txt`): `zone_physics._direct_span`, `step_nodes`, `_stood`, `_run_span`, `valve_store.buffer_loss_kw`, `thermal_model._batch_cop` dominate own time.

## Hard Constraints (NEVER violate)
- **NO budget raises**: NEVER touch `tests/stress_budgets.json` or `tests/structure_budgets.json`!
- **NO per-scenario special cases!** Only a **simple general rule** (either ending the search earlier when tail iterations gain negligible objective, OR removing redundant per-eval work in `_run_span`/`_direct_span`/`_stood`/`buffer_loss_kw` for 1-zone/general solves, OR fixing why the new trajectory/gradient triggers extra line-search/Nelder-Mead/L-BFGS/coordinate iterations compared to `2ac50c3b08`)!
- **ZERO economics / optimality / physics regression**: must keep `tests/optimality.py`, `tests/physics_metamorphic.py`, `tests/backtest.py`, `tests/features_plan.py`, `tests/features_dhw.py`, `tests/structure.py`, `tests/comment_ratchet.py`, and paired `stress.py` scenarios (incl. `shoulder/cycle`, `typical_slab/winter`, `heavy_old/winter`, `shoulder/1z/space`, `flat/1z/dhw`) clean!
- **Author & Committer**: `tvofi <70032254+tvofi@users.noreply.github.com>`.
- **Push ONLY to `refs/heads/handoff-wip/r12-cloud-brc-speed-c`** (strictly NEW commit(s) on top of `f24cf262ab6f829b5e3bc269699020f3df1e315d`, NEVER rewrite `..f24cf262ab`!). If no clean general rule works without hurting optimality/economics, push a single diagnostic commit or status note reporting exact measurements and why!

## Steps
1. Fetch `--no-tags origin refs/heads/handoff-wip/r12-brc-ckpt2`, `origin/probe/pre-t-measure-brc-three-limits`, and `2ac50c3b08`. Inspect `origin/probe/pre-t-measure-brc-three-limits:RESULT.md`, `out/prof-head.txt`, `out/prof-old.txt`, and `harness/prof.py`.
2. Reproduce paired timings + evaluation counts + exact objectives on this clean Linux box for `shoulder/1z/space`, `flat/1z/dhw`, `light_new/winter`, `heavy_old/winter`, `shoulder/cycle`, `typical_slab/winter` on `f24cf262ab` vs `2ac50c3b08`.
3. Diagnose **both** root causes:
   - **Why `898 vs 536` and `1032 vs 850` evaluations?** Inspect the solver iteration trace (`optimizer.py`) on `f24cf262ab` vs `2ac50c3b08` to see which pass/stage adds the extra 362 / 182 evaluations for only `0.0001` objective gain!
   - **Why `1.16x` ns/step?** Inspect `_run_span`, `_direct_span`, `_stood`, `buffer_loss_kw` for avoidable overhead (especially on 1-zone or no-buffer/simple paths).
4. Design and verify a **simple, clean, general** improvement (no scenario hacks, no budget raises, no physics/economics regression!).
5. Measure paired before vs after (`f24cf262ab` vs patched, `>= 5` repeats on the same box) on all 6 scenarios above (evals, CPU ms, stress ratio vs budget, exact objective cost), AND run `tests/optimality.py`, `tests/physics_metamorphic.py`, `tests/backtest.py`, `tests/features_plan.py`, `tests/structure.py`, `tests/comment_ratchet.py` (recording exact unpiped `rc` + verbatim last line of every script run and listing what was NOT run).
6. Commit cleanly on top of `f24cf262ab6f829b5e3bc269699020f3df1e315d` with full paired measurements in the commit body, push ONLY to `refs/heads/handoff-wip/r12-cloud-brc-speed-c`, and stop cleanly.
