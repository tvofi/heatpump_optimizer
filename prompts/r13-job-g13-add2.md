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
HPO_SEAT_KEY: role=fixer group=R13-RECORDS-ONE-READER-add2 model=pro
- Role/Topic: `fixer` / `R13-RECORDS-ONE-READER-add2`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `8f3e2766fc2307bee9cf8b0bd7a1b2dcde7e3348`
- Expected return ref(s): `refs/heads/handoff-wip/r13-records-one-reader-agy`

---

# G13, addition of 2 January: four accepted cards belong to R13-RECORDS-ONE-READER

The owner accepted them on 31 December. The order for G13 did not name them; it holds otherwise, its rules and its two refs unchanged. Build on your own head 8f3e2766fc23. The full texts are on main in `dev/audit/yardstick/round13/EVALUATION.json`, `cards`, by id. Each card: failing check first, one commit, and in BODY.md its enumerator before and after with the null control (`orchestrator.md` section 9 closes the group only on that).

Figures below were read at main 307d9a2dff98 on 2 January. R = `python3 -I`, W12 = `r12=2026-12-21T16:14:23+01:00..2026-12-31T11:04:17+01:00`. Take your own "before" at your head, in the same form.

## 1. E13-ROLE-CLAUSES ("Yes, do it now")
Asks: every block word of round 12 leads to the clause it enforces or to `machinery`, and the blocks of design review, plan review and the verifier are read per clause as those of fix review are.
- Words without a clause in the window: `ci-red`, `conflict`, `absorb-verify`, `code-defect` (taught, mapped to null); `correctness`, `double-fix`, `record-content`, `stress-unmeasured` (untaught). Give each a numbered step of its contract, or the value `machinery` as a row of its own. Read the verdict before you choose the step; none is folded away in silence.
- The other three roles get a map of their own, role by role, beside `VERDICT_CLAUSES`: one word may mean another step in another contract. `design-review.md` already names words in steps 2 to 4 (`product-tradeoff-regression`, `architecture-unsound`, `class-open`, `harness`), `plan-review.md` names `metric-gamed` in step 3; the verifier's contract has none. Design verdicts stand at `design-verdict/<group>` and, this round, on review refs under `probe/`.
- No text in `dev/governance/` here: a word a contract must start to teach goes to RESULT.md as a proposed sentence.
- Your commit puts `code-defect` into `REAL_CATCH`: that moves round 12's `real 13`. Say the new figure and why in BODY.md.
Enumerator: `R tools/audit/seat/review_strength.py --repo . --tree <head> --window "$W12" --by clause`. Before: 4 rows `(no clause)` (6 verdicts), 4 rows `(untaught)` (4 verdicts). After: 0 and 0, each under a step or `machinery`; and a row per role for the other three.
Null control: the five fix-review rows keep their verdicts: step 1 2, step 2 3, step 6 5, step 14 1, step 15 2.
Files: `tools/audit/seat/review_strength.py` with its page, `.claude/workflows/web-fix-wave.js`.

## 2. E13-ROUND-METRICS-CLOSED
Asks: `round_metrics.py produce --round N` fetches from tag N-1 to tag N, also after the stamp. Without the flag, just after a stamp, it refuses instead of writing empty run files. It resumes until every run of the window has its job listing, so `runner_s` prints. The upper end must hold for merges and runs alike.
Enumerator: in an empty directory `produce --round 12`, then `report --round 12`. Before: no such window; after the stamp `ci_runs.json` and `runs.json` were `[]` and the report read `product_green unread`; 1102 of 2025 listings missing. After: `product_green 20/31 = 65%` (the evaluator's figure, by his driver `dev/audit/rounds/round13/evaluation/produce_closed.py`) and `runner_s` as a number.
It costs about 2000 reads of the GitHub interface: once, in the background, resuming at a limit; never beside another heavy reader. If it cannot finish, say how many listings are missing; do not print a part as the whole.
Null control: `produce` without the flag in an open round writes the same files as today, byte for byte, on a fixed set of answers.
Files: `tools/audit/seat/round_metrics.py`, `round_metrics_selftest.py`, its page.

## 3. E13-MERGE-GROUP-LINK
Asks: a batch pull request names every roster group it lands, and the reader credits each group with the batch's merge time.
- `batch_build.py` knows each member's group (`Member.group`): it writes them into the body in one fixed line and refuses a body without it. One owner for that line's grammar, used by writer and reader. A group the line names but the roster lacks is printed, not dropped.
- The row prints batches, and groups per batch, beside n.
Enumerator: `R tools/audit/seat/round_metrics.py report --dir <produced> --repo . --round 13`, `lead_time production`. Before, 2 January: `n=6 groups; 15 production merges name no roster group`, of 21 production merges; round 12: 28 groups, 39 of 69 merges name none. Merged batches carry no such line: credit them from a small table of what each landed, with its source, or print them as unnamed still; never guess from a branch name.
Null control: a pull request of one group reads the same hours before and after.
Files: `tools/audit/seat/round_metrics.py`, `tools/audit/seat/batch_build.py`, their self-tests and pages.

## 4. E13-GATE-RED-CAUSE (comes here from R13-GATE-one-door; it fits "a cancelled run names its cause")
Asks: the gate job writes its reason as one line a program can read: the check or condition that made it red, or `waiting: <what>`; `loop_ledger.py` reads it, and a waiting run is counted as waiting, not as a failure.
- `gate()` already returns the reasons as a list, and the rate-limit path already writes an annotation that the sweep reads. Write the new line the same way, once, from that list. Kinds at least: deferred to another run, this run's own job pending or absent, a named check red, an unusable head.
- **The conclusion of the gate job does not change.** `gate` is a required check, and GitHub lets a required check pass on `neutral` or `skipped`. The card's words "reports as pending or neutral" are met in the ledger's count only; say so in BODY.md.
- Runs without the line (all older ones) read as today. For a sample of 30 older gate-only reds take the reason from the job's log, and print how many were waiting.
Enumerator: `R tools/audit/seat/loop_ledger.py --repo . --roster-ref <roster> --runs <produced>`. Before, 2 January: `gate_reds 287 ... cause unread 65; uncleared 28`, and 246 of the 287 rows have `required failed: none`; round 12: 514 of 726 and cause unread 715 of 853. After: each red with a line has its reason; on old runs show it on a made-up set and on the sample.
Null control: a run with a red product check stays red with that check named; the count of product reds on main (3 of 4 push reds now) does not move; `gate.py --self-test` keeps every old row.
Files: `tools/ci/gate.py`, `tools/audit/seat/loop_ledger.py`, its page.

## Order and report
1, 3, 2, 4; each can stand alone. What is not done by your time limit is named first in RESULT.md, by card id. Files a card adds to your list are allowed; `tools/pr/app_comment.sh` still is not.

## Mandatory Rules
- Return ref: `refs/heads/handoff-wip/r13-records-one-reader-agy` (atop `8f3e2766fc2307bee9cf8b0bd7a1b2dcde7e3348`).
- Probe ref: `refs/heads/probe/agy-g13` (push `PROGRESS` within 10 min of claim and every 30 min; then `RESULT.md` <=20 lines, `BODY.md`, `TITLE.txt`, `TABLE.tsv`, `logs/`).
- Also run `entities.py`, `doc_claims.py`, `structure.py`, `selftest_wiring.py --check`, `tmp_paths.py --check`, and self-tests of every touched tool.

From the second look at the plan for facts with two owners (2 January 2027; main 307d9a2dff98). Check each at your merge base.
- Which words close an issue is typed in 13 files, in three strengths. Run on four lines ("Fixed #12", "close #13", "Fixes: #14", "Closes #15"), batch_build.py finds 4, record_row.py 3, and remerge_main.sh and handoff_push.sh 1 (Closes). The strongest form is GitHub's own. The others: ci_predict.py, carry_audit.py, orchestrator_tick.py, preflight.sh, prepr.sh, cloud_relay.sh, pr-contract.yml, ha_typing_bump.py, selftest_absorb.py. One owner that the Python files import and the shell files call; what runs in a workflow without the repository may keep its copy behind a comparing check. Control: those four lines give the same answer everywhere.
- Which results count as green is typed five times, equal today: merge_train.py:390 and :992, ci_rerun.py:45, record_row.py:820, ruleset_cutover.py:78. gate.py and sweep.py differ for a reason; leave them.
