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
HPO_SEAT_KEY: role=fixer group=r11-outside-hybrid-source-p3c model=inherit
- Role/Topic: `fixer` / `r11-outside-hybrid-source-p3c`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4297`
- Target base/head SHA: `149895bbb475fbc5acf46e3ab12bcaffc18e08dc`
- Expected return ref(s): `refs/heads/handoff/r11-outside-hybrid-source-p3c`, `refs/heads/handoff-body/r11-outside-hybrid-source-p3c`

---

Merge-main reconcile for PR `#4297` (`fix/r11-outside-hybrid-source-p3c`, `R11-OUTSIDE-HYBRID-SOURCE-P3C`) at head `149895bbb475fbc5acf46e3ab12bcaffc18e08dc`.

`origin/main` moved to `0e8b08c803ef` (merge of `#4294`, `R11-OUTSIDE-SOLAR-FORECAST-SENSOR`), and `#4297` now conflicts in `tests/features_plan.py` (coordinator.py, payload.py, strings.json, translations auto-merge).

Steps (contract `dev/governance/roles/fixer.md`; scoped checks only on this 2-vCPU VM):
1. `git fetch --no-tags origin main 149895bbb475fbc5acf46e3ab12bcaffc18e08dc`; detached worktree at the head; `git merge origin/main`.
2. Resolve `tests/features_plan.py` keeping BOTH sides (`#4294`'s PV forecast plan checks and `#4297`'s hybrid-source P3C plan checks); verify auto-merged `strings.json`/`translations/*.json` stay valid JSON with both key sets.
3. Verify: `PYTHONPATH=tests/hastub python3 tests/features_plan.py`, `tests/features_model.py`, `tests/features_surface.py`, `tests/entities.py`, `tests/guard_pins.py`, `tests/structure.py`, `tests/comment_ratchet.py --base origin/main`, `node tests/card.mjs`, `python3 -I tools/pr/ci_predict.py --base origin/main`, `git merge-tree --write-tree origin/main HEAD`. If `tests/closures.json` needs a re-record for the merged files, record only the scoped scripts (never a full `derive_closures.sh`).
4. Update the PR body `## Head` to the new merge commit (keep other sections; add any new red to `## Red checks`) and lint: `node tools/policy/policy_lint.mjs --pr-body <body> --head <new-sha>` → 0 errors.
5. Push the merge commit to `refs/heads/handoff/r11-outside-hybrid-source-p3c` and the body via `bash tools/audit/seat/body_push.sh r11-outside-hybrid-source-p3c <body>`. Do NOT push the PR branch; the local orchestrator relays.
