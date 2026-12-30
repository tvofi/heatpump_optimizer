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
HPO_SEAT_KEY: role=fixer group=r12-cloud-m2-polish model=inherit
- Role/Topic: `fixer` / `r12-cloud-m2-polish`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `e6494df9f1ae41f006d10eac922fbf4f9bd0d47b`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-m2-polish`

---

Build TWO tiny, clean, atomic commits (ready to cherry-pick onto Merge 2 `handoff/r12-m2-joined`) on top of `e6494df9f1ae41f006d10eac922fbf4f9bd0d47b` (`origin/handoff/r12-m1-final`) on clean Linux cloud hardware!

Fetch `--no-tags origin refs/heads/handoff/r12-m1-final`, `origin/handoff/r12-l1-partb`, and `origin/probe/pre-t-review-l1-partb-6714408a`, and checkout `e6494df9f1ae41f006d10eac922fbf4f9bd0d47b`.

## Commit 1: Two text corrections in `tests/env_drift.py` `RUNNER_CONDITIONAL_5030` (`msg-r12-m1-notes-1646`)
In `tests/env_drift.py` inside `RUNNER_CONDITIONAL_5030` (text ONLY — change NO number, NO check, NO other line!):
1. The text currently says a cost difference of `0.124 %` is *"within main's own spread between the two kernels"* (which is `0.116 %`; `0.124 > 0.116`). Change that phrase to: **`about the size of main's own spread between the kernels, 0.116 %`**.
2. The text currently blames the revert of `#5026`. Change the cause statement to: **the removal of `_start_anchor` from `optimizer.py`**.
Verify `python3 tests/env_drift.py --claims-only 5f85c2f1743fcf3e5db7ce83e10010721040c5d1` (`rc=0`) and `python3 tests/comment_ratchet.py` (`rc=0`)!

## Commit 2: `tools/audit/seat/closeout.py` — refuse ALL 7/7 planted round documents (`msg-r12-l1b-1558` item 3)
1. First bring `tools/audit/seat/closeout.py` from `origin/handoff/r12-l1-partb` (`6714408ab1130e389cd39c3db30268efe2f6d3bf`) cleanly into the tree (`git checkout origin/handoff/r12-l1-partb -- tools/audit/seat/closeout.py`).
2. Read `origin/probe/pre-t-review-l1-partb-6714408a:harness/closeout_plants.py` and `RESULT.md` Finding 3.
3. Update `tools/audit/seat/closeout.py` so it:
   - Searches the round tag across the **whole path** of every non-exempt file under `dev/programme/` (not just basename and not just 4 folders!),
   - Allows `-` or `_` before the round number (e.g. `round-12`, `r-12`, `round_12`),
   - Also catches **older rounds** `1..n` (e.g. `round11/state/FLOW-BOARD.md`, `triage/r11-roundend.md`),
   - Refuses **ALL 7 of 7** planted files in `harness/closeout_plants.py` (`r12-plan.md`, `triage/round12/roundend.md`, `triage/round-12-roundend.md`, `rosters/r12-notes.json`, `proposals/r12-proposals.md`, `round11/state/FLOW-BOARD.md`, `triage/r11-roundend.md`), while **all 4 valid files still pass** cleanly!
4. Add self-test cases in `tools/audit/seat/closeout.py` (`--self-test`) covering ALL 7 planted patterns + the 4 valid pass controls!
5. Extract `origin/probe/pre-t-review-l1-partb-6714408a:harness/closeout_plants.py` to `/tmp/closeout_plants.py` (do NOT commit it into the repo!), run `python3 /tmp/closeout_plants.py .`, and confirm **7/7 planted files refused and 4/4 valid files pass**!

## Hard Constraints
- **Author & Committer**: `tvofi <70032254+tvofi@users.noreply.github.com>` on both commits.
- **NO budget raises**, do NOT touch `tests/structure_budgets.json`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`.
- **Push ONLY to `refs/heads/handoff-wip/r12-cloud-m2-polish`** (do NOT push `handoff-body/*`, `handoff/*`, `probe/*`, `review/*`).

## Verification at Committed HEAD (exact unpiped `rc` + verbatim last line + NOT RUN list)
- `python3 tools/audit/seat/closeout.py --self-test`
- `python3 /tmp/closeout_plants.py .` (showing 7/7 refused, 4/4 valid pass)
- `python3 tests/env_drift.py --claims-only 5f85c2f1743fcf3e5db7ce83e10010721040c5d1`
- `python3 tests/comment_ratchet.py`
- `python3 tests/structure.py`
- `python3 tests/closure.py canonical` and `python3 tests/closure.py no-copies`
Include all exact `rc` + verbatim last lines + NOT RUN list in the commit body and queue status note, push ONLY to `refs/heads/handoff-wip/r12-cloud-m2-polish`, and stop cleanly.
