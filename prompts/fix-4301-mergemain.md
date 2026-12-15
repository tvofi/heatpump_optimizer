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
HPO_SEAT_KEY: role=fixer group=r11-outside-wood-masonry-heater model=inherit
- Role/Topic: `fixer` / `r11-outside-wood-masonry-heater`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4301`
- Target base/head SHA: `b6f1099624de0ebd956b07f316b011193bbc9a66`
- Expected return ref(s): `refs/heads/handoff/r11-outside-wood-masonry-heater`, `refs/heads/handoff-body/r11-outside-wood-masonry-heater`

---

Merge-main reconcile AND red repair for PR `#4301` (`fix/r11-outside-wood-masonry-heater`, `R11-OUTSIDE-WOOD-MASONRY-HEATER` part 1) at head `b6f1099624de0ebd956b07f316b011193bbc9a66`.

Two problems:
A. `origin/main` moved to `0e8b08c803ef` (merge of `#4294`, `R11-OUTSIDE-SOLAR-FORECAST-SENSOR`), and `#4301` now conflicts in `custom_components/heatpump_optimizer/config_flow.py`, `strings.json`, and `translations/{da,de,en,fi,nb,sv}.json` (both PRs add options-flow fields).
B. Required check `governance / instrument-self-tests` (run `49464526262`, job `152270340145`) concluded FAILURE at this head; an earlier partial read showed `AttributeError: module '__main__' has no attribute '_fold_worker'` / `_pickle.PicklingError` inside the `SELFTEST-SCOPE MUTANTS` step. Read the job log (`gh run view --job 152270340145 --repo tvofi/heatpump_optimizer --log-failed` once the run completes, or `gh api repos/tvofi/heatpump_optimizer/actions/jobs/152270340145/logs`) and determine whether this PR's diff introduced it (`python3 -I tools/audit/seat/merge_train.py introduced b6f1099624de0ebd956b07f316b011193bbc9a66`) or it is pre-existing/flaky.

Steps (contract `dev/governance/roles/fixer.md`; scoped checks only on this 2-vCPU VM):
1. `git fetch --no-tags origin main b6f1099624de0ebd956b07f316b011193bbc9a66`; detached worktree at the head; `git merge origin/main`.
2. Resolve conflicts keeping BOTH sides: `#4294`'s `pv_forecast_entities` option/selector/strings and `#4301`'s wood/masonry heater options. Keep all six translation files in sync and valid JSON.
3. If B is introduced by this PR, fix it at its root (e.g. a worker function must be importable at module level to pickle under multiprocessing spawn) with a failing check first; if not introduced, record the evidence in the body's `## Red checks`.
4. Verify: `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`, `tests/entities.py`, `tests/features_inputs.py`, `tests/guard_pins.py`, `tests/structure.py`, `tests/comment_ratchet.py --base origin/main`, `node tests/card.mjs`, `python3 -I tools/pr/ci_predict.py --base origin/main`, `git merge-tree --write-tree origin/main HEAD`, plus the specific self-test that failed in B.
5. Update the PR body (`## Head` = new commit, `## Red checks` answering every red including `tests / replay` CPU noise and B) and lint: `node tools/policy/policy_lint.mjs --pr-body <body> --head <new-sha>` → 0 errors.
6. Push to `refs/heads/handoff/r11-outside-wood-masonry-heater` and the body via `bash tools/audit/seat/body_push.sh r11-outside-wood-masonry-heater <body>`. Do NOT push the PR branch; the local orchestrator relays.
