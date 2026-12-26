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
HPO_SEAT_KEY: role=fixer group=ciproxy-batch-tools-33a9a0e7-cont model=flash_lite
- Role/Topic: `fixer` / `ciproxy-batch-tools-33a9a0e7-cont`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/ciproxy-batch-tools-33a9a0e7-cont`, `refs/heads/handoff-body/ciproxy-batch-tools-33a9a0e7-cont`

---

## Antigravity Cloud Migration Header
- Push to the exact return ref specified below (`ciproxy/batch-tools-33a9a0e7-cont`), overriding any generic `fixer` ref.
- Continuation of `ciproxy-batch-tools-33a9a0e7` (previous partial result at `origin/ciproxy/batch-tools-33a9a0e7` `629f9573` stopped at expected `wave-script rc=1` because this batch deletes `.claude/workflows/web-decomp-stage.js`).

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | python3 -I tools/audit/seat/ref_privacy.py`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

# ciproxy-batch-tools-33a9a0e7-cont

Decision: complete the unrun checks for the tools batch `33a9a0e73d92e8fcc9f8fa9d3b9668a3e374b916` after the expected `wave-script` failure (`web-decomp-stage.js` deleted by this batch).

tvofi/heatpump_optimizer. Read-only: no pull request, no branch push except your result ref `ciproxy/batch-tools-33a9a0e7-cont`.

Do NOT re-run `wave-script` (already recorded in `origin/ciproxy/batch-tools-33a9a0e7` with `rc=1`, `ENOENT .../.claude/workflows/web-decomp-stage.js` deleted by this batch, which is the known named admin-merge reason). Do NOT stop early on a single step failing — run EVERY remaining step below and record each command's `rc`, full failing lines (+3 lines after), and last 40 lines behind `    | ` in `RESULT.md`.

First merge check target:
- head: `33a9a0e73d92e8fcc9f8fa9d3b9668a3e374b916` (`refs/heads/handoff-wip/r12-batch-tools6`, else `VERDICT: SETUP-REFUSED`)
- base main: `0bba75592750000e6ef6c349aba9be5db8cb853a` (or live `origin/main` — record both `main=` and `tree=` in `RESULT.md`).
- Set `PYTHONPATH=tests/hastub` for test scripts run outside `tests/run.sh`.

Run every unrun step from `ciproxy-batch-tools-33a9a0e7` (use `$HOME/whole.py` from `git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:whole.py > $HOME/whole.py` with a plan that omits `@wave`, OR run the steps directly if `whole.py` stops on the first failure — the goal is that EVERY step below actually executes and has its `rc` recorded, no `NOT RUN`):

1. `structure :: python3 tests/structure.py`
2. `check_scopes :: python3 tools/audit/check_scopes.py --repo . --ref HEAD`
3. `derive_closures :: on Linux, derive_closures for this head (dev/governance/rules/gate-scoping.md)`
4. `closure-check :: tests/closure.py check over the folder the line above wrote, inert reads named`
5. `entities :: env -u PYTHONDONTWRITEBYTECODE python3 tests/entities.py`
6. `arch_score :: python3 tests/arch_score.py` (give it the time it needs to end; a stopped run is no result)
7. `prepr_self_test :: bash tools/pr/prepr.sh --self-test` (keep FULL output in the log; one failing of 632 is expected, name it verbatim)
8. `class_ratchet :: python3 tests/class_ratchet.py`
9. `typing_ruler :: python3 tests/typing_ruler.py`
10. `comment_ratchet :: python3 tests/comment_ratchet.py --base 0bba75592750000e6ef6c349aba9be5db8cb853a`
11. All `policy-docs` run steps from `.github/workflows/governance.yml` (`policy_lint`, `hooks_test`, `rules_sync`, `codeowners_gap`, `fragments_sync`, `machinery_ratchet`, `field_coverage`), each as written there.
12. All diff-scoped `instrument-self-tests` steps (`@selftests`).

(If any script named above is not at that path, find it under `tools/` or `tests/` by its name and run it the way CI runs it.)

Note: `fold_ledger check` already exited `rc=0` in `origin/ciproxy/batch-tools-33a9a0e7` (re-running is optional). The line `UNRECORDED-BARRIER for N-instrument-locator` from `fold_ledger.py` is inherited from main `d46b45d3`: name it as inherited, not this PR's failure.

Write `RESULT.md` with:
- `head=33a9a0e73d92e8fcc9f8fa9d3b9668a3e374b916`
- `target=33a9a0e73d92e8fcc9f8fa9d3b9668a3e374b916`
- `main=<sha>`
- `tree=<sha>`
- A summary line per planned command with `rc=<rc>` (none `NOT RUN`)
- Full FAIL output (+3 lines) and last 40 lines behind `    | ` for every step with `rc != 0`
- Explicit `NOTE: wave-script skipped (already ran in ciproxy/batch-tools-33a9a0e7 with expected rc=1 for deleted web-decomp-stage.js)`
- One final `VERDICT:` line (`PART-PASS tools-batch-cont` if all checks ran cleanly except known expected items, or `FAIL` with the `REASON:` line immediately above).

Push `RESULT.md` and `logs/` to `refs/heads/ciproxy/batch-tools-33a9a0e7-cont`.

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `ciproxy-batch-tools-33a9a0e7-cont`
