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
HPO_SEAT_KEY: role=fixer group=r11-n-confounded-learner model=pro
- Role/Topic: `fixer` / `r11-n-confounded-learner`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r11-n-confounded-learner`, `refs/heads/handoff-body/r11-n-confounded-learner`

---

You are the **Fixer** (`dev/governance/roles/fixer.md`) for newly routed Round 11 group **`R11-N-CONFOUNDED-LEARNER`** (`size: M`, `issues: [3760]`, `fixes: [3760]`).

Read first in a detached worktree of `origin/main` (post-`#4290` `36117e2512`):
1. `CLAUDE.md`, `dev/governance/roles/fixer.md`, `dev/governance/roles/root-cause.md`, `dev/governance/rules/defect-root-cause.md`, `dev/governance/rules/finding-propagation.md`, `dev/governance/rules/claim-files.md`.
2. `dev/audit/rounds/round11/sweep-N-confounded-learner.md` on `origin/main`, plus Issue `#3760` (`gh issue view 3760`), and `PR #4290` `## Forward-carry` (`gh pr view 4290`).
3. Fetch `origin/handoff/audit-r11-register` (`git fetch origin refs/heads/handoff/audit-r11-register`) and extract/run in `/tmp`:
   - `dev/audit/rounds/round11/D14/sweep_N_confounded_learner.py` (`--controls`)
   - `dev/audit/rounds/round11/D14/probe_N_unobserved_dhw.py`
   - Any related `D12-s3-03`, `D2-s3-09`, `D2-s3-11`, `D7-s2-01` harnesses referenced in `#3760`.

## Scope & Execution Contract
1. Measure every open item of `#3760` at `origin/main`:
   - `probe_N_unobserved_dhw.py` (`coordinator._fold_measured_cop` line ~5034 and `coordinator._async_learn_lower_floor_loss` via `_interval_measured_heat_kw` line ~1010), plus check whether the other sweep instances in `#3760` (`heat_energy.py` `space_heat_kw`, `DrawRange.observe_ceiling`, `_fold_internal_gains`, `dhw_learning.async_learn_usage`, `comfort_learning`) are already closed or still live.
   - Measure `#4290` Forward-carry `Carry: #3760` (`dev/audit/intake/4239/repro_slab_restart.py` + `twozone_lower_carry.py --restart-every 24 --cycles 96 --no-oracle-slab --power-entity` `min_scale=0.8539` initial `room + 1.0` slab seed / flush transient). Fix only what genuinely belongs in this group's seam (`coordinator.py` / `tests/features_model.py` or adjacent learner guards if still unguarded; if scope grows past ~400 lines or crosses into frozen external seams, split cleanly or propagate).
2. Follow `fixer.md` steps 2–8: failing test first, production fix + null controls (`--features` + baseline invariance), `tests/structure.py` (`0` budget raises!), `mutation_table.py --pin-killed --scope changed --base origin/main` + `mutant_run.py --probe`, `ci_predict.py`, `doc_claims.py`, and pre-PR checks (`NODE`/`python3`, **never** run full `tests/run.sh` or full `tests/replay.py`).
3. Produce the `defect-root-cause.md` / `root-cause.md` record (or build the `<1s` static enumerator barrier in `tests/` as proposed in `dev/audit/rounds/round11/sweep-N-confounded-learner.md`, remembering `tests/closures.json` / `tests/entities.py` classification if adding any new tracked file!).
4. Push code to **`refs/heads/handoff/r11-n-confounded-learner`** and full PR body (matching `.github/PULL_REQUEST_TEMPLATE.md` including `Closes #3760` only if all instances are 0 + controls hold + RCA complete, `## Mutation proof`, `## Null control`, `## Architecture score`, etc., verified with `ref_privacy.py body-lines` and `policy_lint.mjs --pr-body`) to **`refs/heads/handoff-body/r11-n-confounded-learner`**.
