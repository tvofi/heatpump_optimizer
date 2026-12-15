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
HPO_SEAT_KEY: role=fixer group=r11-n-confounded-learner model=inherit
- Role/Topic: `fixer` / `r11-n-confounded-learner`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4308`
- Target base/head SHA: `8c157394cf403e23b8e4dcb712815bc40e152b7a`
- Expected return ref(s): `refs/heads/handoff/r11-n-confounded-learner`, `refs/heads/handoff-body/r11-n-confounded-learner`

---

Merge-main reconcile for PR `#4308` (`fix/r11-n-confounded-learner`, `R11-N-CONFOUNDED-LEARNER`) at head `8c157394cf403e23b8e4dcb712815bc40e152b7a`.

`origin/main` moved to `0e8b08c803ef` (merge of `#4294`, `R11-OUTSIDE-SOLAR-FORECAST-SENSOR`), and `#4308` now conflicts in `tests/entities.py` (content conflict; `coordinator.py` auto-merges).

Steps (contract `dev/governance/roles/fixer.md`; scoped checks only on this 2-vCPU VM):
1. `git fetch --no-tags origin main 8c157394cf403e23b8e4dcb712815bc40e152b7a`; detached worktree at the head; `git merge origin/main`.
2. Resolve `tests/entities.py` keeping BOTH sides: `#4294`'s `pv_forecast` closure/entity checks and `#4308`'s N-confounded-learner AST enumerator + guard/probe registration barrier. Do not drop either side's checks.
3. Verify: `PYTHONPATH=tests/hastub python3 tests/entities.py`, `tests/features_model.py`, `tests/guard_pins.py`, `tests/structure.py`, `tests/comment_ratchet.py --base origin/main`, `python3 -I tools/pr/ci_predict.py --base origin/main`, `git merge-tree --write-tree origin/main HEAD`.
4. Update the PR body `## Head` to the new merge commit (keep all other sections; add any new red to `## Red checks`), and lint it: `node tools/policy/policy_lint.mjs --pr-body <body> --head <new-sha>` must report 0 errors.
5. Push the merge commit to `refs/heads/handoff/r11-n-confounded-learner` and the body via `bash tools/audit/seat/body_push.sh r11-n-confounded-learner <body>`. Do NOT push the PR branch; the local orchestrator relays.
