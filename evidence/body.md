R11-CLOSEOUT-POLICY-FRICTION: wire the inherited-red read into bus.sh, ci_rerun.py and ci_pause.py, re-land prepr 7d rules A and B, dispose eight friction keys

R11-CLOSEOUT-POLICY-FRICTION: the eight governance-cron friction keys of round 11's closeout, each re-derived at the merge base `e648b60aae` with the command its issue body names, plus the three carries absorbed from R11-CARRY-POLICY-BUDGETS. Two keys get a repair, both from a merged RCA under the orchestrator's ruling (mandate 6893738184): #3656 wires P-R11-CIRED-INHERITED into `bus.sh` dispatch, `ci_rerun.py` and `ci_pause.py`, and #3314 re-lands rules A and B of P-R11-MUTATION-VACUOUS in `prepr.sh` step 7d. The other six are disposed with their measured evidence, and none of them gets new instrument work.

Issues disposed (the roster group lists them under `issues` with `fixes` empty, so none is closed by keyword; each closes by its disposition below): #3313, #3314, #3369, #3637, #3656, #3706, #3922, #3961.

Dispositions (`delivery-status-tracking.md`):
- #3656 `ci-red`: **repaired, which changes future PR heads, not the keying rule.** A `pull_request` run tests the head merged with main as it stood when the run was created, and `rerun-failed-jobs` keeps that merge commit. So a head whose red is main's own red is re-run into the same red (`dev/audit/rca/R11-CIRED-INHERITED.md` sections 3 and 8). `dev/audit/rca/inherited_red.py`, which was in the tree but wired nowhere, now gates the three POST/dispatch sites:
  - **`bus.sh` `review_gate`, a pending head** (main's head-readiness part B: pending mints nothing, rc 3): `tip=green` returns `REPAIR-OWED` (rc 5) naming a merge of `origin/main` (`remerge_main.sh`), never a re-run. `tip=red` and an unread answer stay pending (an unread head is never CLEAR), and the `PENDING` line says which.
  - **`bus.sh` `review_gate`, a not-ready head:** the `REPAIR-OWED` line also names the inheritance. `inherited_red.py` reads the main the run merged, which `classify --stage review`'s red-at-main's-tip class does not: a red the classifier calls `red-introduced` can still be inherited from the merged base. A moved head refuses before the read.
  - **`ci_rerun.py` and `ci_pause.py` resume:** they POST nothing on `INHERITED` or `UNREAD`. `ci_pause.py` drops the record on `tip=green` and keeps it otherwise.
  - The merge decision (`required`) is unchanged, and no new refusal class is added.
- #3314 `mutation-vacuous`: **repaired, which changes future PR bodies.** `unpinned_line()` gains rules A and B, rebuilt from the RCA's section 3 text because the `vacuous_probe.py` prototype is not in the tree. Rule C (LINE_REVERT) was already in `mutant_run.py` and in `fixer.md` step 2.
  - **Rule A** refuses a body sentence saying that a site in, from or inside `` `f` `` was deleted while the head still draws a changed-line mutant in `f`, where `f` is a drawn site's file (whole, a trailing path, or `path:line`) or the `def` enclosing a drawn site (the RCA's section 6.1 shape, "the cap guard in `_boost_ceiling_c` was deleted"). One site table (key, file, enclosing `def`) feeds rules A and B, so both read the same function.
  - **Rule B** refuses "pinned by mutation-autofix" on the one drawn site of a function that the body records as equivalent or surviving.
  - Each refusal prints its repair.
  - `body_push`'s predictor, which the RCA also names, runs prepr and inherits the narrowing.
- #3706 `tools/audit/briefs/fixer.md`: **the keying-defect premise is refuted, so there is nothing to repair.** `tests/layout.json` maps `dev/governance/roles/fixer.md` to its old path, and `canon()` (`tools/policy/counts.mjs`) returns that OLD spelling. So `tools/audit/briefs/fixer.md` is the canonical key for the live fixer contract and not a split key. The count is real friction cited against that contract (the `#2221` block of `tests/entities.py` pins the mapping).
- #3369 `other (untaught) (family)`: **stays open as the standing drift signal.** `dev/audit/rca/R11-CARRY-UNTAUGHT-KEYING.md` section 4 records the refusal: a keying change moves nothing and teaching words was refused, so its cost is zero and nothing is built.
- #3637 `introduced-red`, #3961 `head-moved (rework)`, #3313 `class-open`, #3922 `tests-red`: **counts re-derived and recorded below; each issue stays open for its round-end family analysis** (`defect-root-cause.md`, "machinery friction is counted by family … and analysed per family at round end"). No merged RCA names a cause for introduced-red, class-open or tests-red. `dev/audit/rca/R10-RCA-HEADMOVED.md` covers rework through round 10 only. Under the ruling, no new instrument work starts here.

Policy: no seat brief changes. Section 8's interim brief text ("before any `rerun-failed-jobs` of a PR run, run `inherited_red.py`") was an overlay until the wiring landed, and this PR lands it. A sweep of `dev/governance/**`, `.claude/skills/**`, `.claude/workflows/**`, `CLAUDE.md`, `AGENTS.md` and `tools/audit/seat/instruments/*.md` for `rerun-failed-jobs|rerun|re-run|ci_rerun|ci_pause` finds no sentence telling a dispatch, relay, merge or steward seat to re-run CI by hand. Every hit describes the train's own re-run or restricts one (`ci_pause.py.md`: "When: only through the train"). The instrument docs `bus.sh.md`, `ci_rerun.py.md` and `ci_pause.py.md` describe the new hold.

Merge of `origin/main` (this head): main replaced dispatch's inline classify block with `review_gate` (`classify --stage review`; `CHEAP_CHECKS` and `pending_checks` removed; `confirm` reads its post back through `posted-verdict`), which conflicted with this branch's inline inherited read in `bus.sh` and `bus.sh.md`. Resolution keeps main's gate and moves the inherited read inside it, as above. The branch's WAIT-dispatch-after-cheap-checks path is gone with main's, so its WAIT cases are re-expressed against pending (rc 3). The self-test keeps main's `posted` stub and this branch's `inherited` stub; the `pending` stub goes with its reader. `tests/closures.json` and `tools/pr/prepr.sh` merged without conflict.

Opener repair (r4): the opener's prepr against `origin/main` `e648b60aae` refused twice, both from `ci_pause.py`'s new `import ci_rerun`:
- `agreement lane`, `agreement_py restore: 25 closure file(s), 24 covered … 1 missing`: `tools/audit/seat/ci_rerun.py` joins the wave-script job's "Restore the check source from the base commit" list in `.github/workflows/governance.yml`, beside `ci_pause.py`. The read is the fix's own (the inherited-red read `ci_pause.py` gates its resume on), so the file is restored rather than the read removed.
- `ci predict`, `SELF-TEST READS UNDER-SCOPED tests/entities.py: tools/audit/seat/ci_rerun.py`: `ci_rerun.py` leaves the `tools/audit/seat/` INERT prefix through `INERT_EXCEPT` in `tests/closure.py` (the route `ci_priority.py` and `ci_pause.py` took), and `tests/entities.py`'s closure is re-recorded with `tests/derive_closures.sh --single tests/entities.py` on Linux. Its `tests/closures.json` delta is the one added path.

Alternatives: moving `inherited_red.py` into `tools/audit/seat/` would put its self-test in the instrument lane. It stays at the RCA's path because the ruling names that file, and the move would re-point RCA prose and closures for no behaviour change.

## Head

`0f1921d315c6bea11b95d6b958a36b17aa744b98` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

`f75c7f2d8d28b1d7e35feba5d5260a88231c6864` is this PR's head, round 2: one commit on `0ce2c62c51` answering the review block (`verdict/4081` at `8d71478a20`). `git merge-tree --write-tree origin/main HEAD` against `origin/main` `60aa20a774` reports no conflict, so main is not merged in (`fixer.md` step 6).

- **Block (rule A read only the path):** rule A now also matches the backticked name against the `def` enclosing each drawn site, read by the same `encl()` rule B used. Self-test: a refusal naming `_boost_ceiling_c`, which holds the drawn site `m.py:2`, and a null control naming `other`, a `def` in the same file that holds none.
- **Finding (`ci_rerun.inherited_read`'s exception branch unpinned):** two self-test checks: an injected runner that raises reads rc 2 with an `UNREAD` line, and `run()` with that read POSTs nothing and prints `HOLD UNREAD`. No production line changed.

Round 1's head text follows.

`0ce2c62c51d00b90f2c92f57404caab646924a3f` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

`357d44970b122e75e1c3ca504c03c2cd4c54c67b` is the live head's repair of the `instrument-self-tests` red: `CiPause` read `inherited_red.py` through its own subprocess, outside the `train.run` every other pause read takes, so merge_train's self-test reached the real reader offline and held the resume. `ci_rerun.inherited_read` now takes the caller's runner and `CiPause` passes `train.run`, so every fake train intercepts the read (routing chosen over injecting in each arm, which would leave other constructions open). The earlier head text follows.

`c85da324f88b3daeeff27c9198bd8645625c8b72`, a merge of `origin/main` `d81251b24362c0fb2249a48e90a6e35e839915de` into `050dd5b31e` (measured `2026-12-04T05:28Z`; `git merge-tree --write-tree origin/main HEAD` reports no conflict). The friction counts under `## Figures` stay as measured at `e648b60aae`; the self-tests marked `050dd5b31e` were not re-run at this head except where a figure names it.

## Mutation proof

Round 2 (hand mutants; neither line is a `mutant_run.py` `LINE_REVERT` draw: one is shell, the other a line added in round 1):
- `prepr.sh` rule A, failing test first: with the two function-name cases added and `unpinned_line` unedited (head `0ce2c62c51`), `bash tools/pr/prepr.sh --self-test` printed `589 passed, 2 failed`, the refusal case and `and names the function and the key`.
- `prepr.sh` rule A, the fix's predicate reverted (`F[i] == t ||` deleted from the match at this head): `bash tools/pr/prepr.sh --self-test` printed `588 passed, 3 failed`: `7d rule A refuses a 'deleted' sentence naming the function that holds a drawn site (RCA 6.1) (got 0, wanted 1)`, `and names the function and the key`, and the TTL-30 `lreds` case (`a bound under a minute keeps a read made seconds ago`), a wall-clock check outside 7d that also failed in the concurrent post-fix run (`590 passed, 1 failed`) and passed when the post-fix run was repeated alone; the reviewer's probes (below) read rc 0 on both function-name rows.
- `ci_rerun.py`, the reviewer's hand mutant `return 2, f"UNREAD {e}"` -> `return 0, ...`: `python3 -I tools/audit/seat/ci_rerun.py --self-test` printed `21 checks, 2 failed` (`R11: a runner that raises reads UNREAD (rc 2), never CLEAR: got (0, True), want (2, True)` and `R11: a raising inherited read re-runs nothing`); restored, `21 checks, 0 failed`.

Round 1:
- `python3 tools/audit/seat/mutant_run.py --probe --diff 6c57eb2ee6...HEAD --mutant 'tools/audit/seat/ci_rerun.py:148 LINE_REVERT' --cmd 'python3 -I tools/audit/seat/ci_rerun.py --self-test'`: `PROOF tools/audit/seat/ci_rerun.py:148 LINE_REVERT: killed by tools/audit/seat/ci_rerun.py, which the diff changed; green on the head and on an inert edit`
- The predicate, not the tail: the same probe with `--cmd 'python3 -I tools/audit/seat/ci_pause.py --self-test'` prints three lines:
  - `PROOF tools/audit/seat/ci_pause.py:244 GUARD_OFF: killed by tools/audit/seat/ci_pause.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/audit/seat/ci_pause.py:248 GUARD_OFF: killed by tools/audit/seat/ci_pause.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/audit/seat/ci_pause.py:244 CONST_SWAP: killed by tools/audit/seat/ci_pause.py, which the diff changed; green on the head and on an inert edit`
- `bus.sh` (the fix's revert, failing test first): with the six R11 cases added and the dispatch block unedited, `bash tools/audit/seat/bus.sh --self-test` printed `256 checks, 5 failed` (cases a to e). The sixth, the RED-plus-CLEAR null control, passed as it should.
- `bus.sh` at this head, a hand mutant of the merged overlay's predicate: `review_gate`'s `*"tip=green"*) true` changed to `*"tip=NOPE"*) true`, then `bash tools/audit/seat/bus.sh --self-test` printed `260 checks, 1 failed` (`R11: a pending head at an inherited red with main's tip green owes a remerge`); restored, `260 checks, 0 failed`.
- `prepr.sh` 7d (the fix's revert, failing test first): with the A and B cases added and `unpinned_line` unedited, `bash tools/pr/prepr.sh --self-test` printed `579 passed, 4 failed` (at the pre-merge base `e648b60aae`), the four refusal assertions of A1 and B1. A hand mutant restored the pre-fix rule-A slice, which reads `$0` at offsets taken from the already-shortened lower-cased copy. Against the line "The check in `Long.Name.Here` and the guard in `m.py` were deleted." it returned rc 0 (`disposes of all 1 site(s)`). The head returns rc 1 naming `` site in `m.py` ``. This case is now in the self-test.

## Null control

- Round 2, the reviewer's harness at both ends (`verdict/4081` `evidence/t.sh`, `t2.sh`, `t3.sh`, with `unpinned_line` extracted verbatim from each `prepr.sh`, plus one row naming `other`): at `0ce2c62c51` the rows `A function-name form` and `A RCA 6.1 shape` read rc 0; at this head both read rc 1 (`rule A: <D>/m.py:2 GUARD_OFF -- body says a site in `_boost_ceiling_c` was deleted`). The null row naming `other`, which holds no drawn site, reads rc 0 at both ends, and the other ten rows read the same rc at both ends. Rule A's input domain over those rows: a file named whole, `inside`/`removed`, `path:line`, a fenced line, a function holding a drawn site, a function holding none.
- At `357d44970b`: `python3 -I tools/audit/seat/merge_train.py --self-test` printed `867 checks, 0 failed` (the `wait_ci` pause arm failed at `5cb09890a7`), `ci_pause.py --self-test` `29 checks, 0 failed`, `ci_rerun.py --self-test` `19 checks, 0 failed`.
- `bus.sh` at this head: pending with the inherited read CLEAR prints main's `PENDING` line byte-for-byte (`outhas -qxF`), and not-ready with CLEAR prints a `REPAIR-OWED` line that does not mention inheritance. Every main dispatch case runs with the stub answering CLEAR and still passes (`260 checks, 0 failed`).
- `ci_rerun.py`: the existing live-POST case with CLEAR injected POSTs exactly `repos/tvofi/heatpump_optimizer/actions/runs/<latest_failed>/rerun-failed-jobs` (`19 checks, 0 failed`).
- `ci_pause.py`: `head clears -> rerun-failed-jobs on each recorded run` and `a leftover record is resumed at the next train's start` pass with CLEAR (`28 checks, 0 failed`).
- `prepr.sh` 7d has three null controls, each rc 0:
  - a "deleted" sentence for `other.py`, a file with no drawn site;
  - the same equivalent-mutant body with the site disposed "pinned by a value check";
  - two drawn sites in one function, so it is not the one drawn site.
  - All existing 7d cases pass (`588 passed, 0 failed` at `050dd5b31e`).
- Carries 0 to 2 at the base: `node tools/policy/policy_lint.mjs` prints `TOTAL: 0 error(s) across 58 policy file(s)` and no orphan or named-docs row, so the null control the carry asks for has nothing to show before or after.

## Figures

Friction counts, PRs / entries per key, each from the issue's own command at `e648b60aae`, rule `policy_lint.mjs --stats` (rows marked `<- at or over threshold`; a key under threshold carries no marker):
- #3656 ci-red, `node tools/policy/policy_lint.mjs --stats --since v10.1.12`: `5 / 6` (73 merged, 64 parsable)
- #3314 mutation-vacuous, `node tools/policy/policy_lint.mjs --stats --since v10.1.8`: `10 / 14` (112 merged, 101 parsable)
- #3369 other (untaught) (family), `node tools/policy/policy_lint.mjs --stats --since v10.1.14`: `5 / 14` (54 merged, 46 parsable)
- #3961 head-moved (rework), same command: `5 / 12`
- #3313 class-open, `node tools/policy/policy_lint.mjs --stats --since v10.1.4`: `10 / 11` (157 merged, 144 parsable)
- #3922 tests-red, same command: `6 / 7`
- #3706 tools/audit/briefs/fixer.md, `node tools/policy/policy_lint.mjs --stats --since v10.0.2`: `18 / 28` (311 merged, 281 parsable)
- #3637 introduced-red, `node tools/policy/policy_lint.mjs --stats --since v10.0.0`: `10 / 10` (343 merged). The first run printed `skip merge-enumeration … HTTP 500 … UNCHECKED this run, not confirmed empty` with 0 merged. The figure is the clean rerun.

Self-tests at `050dd5b31e` (`bus.sh` at this head):
- `bash tools/audit/seat/bus.sh --self-test`, `HPO_BUS_STATE` unset, at `c85da324f8`: `260 checks, 0 failed`; `bash -n tools/audit/seat/bus.sh` exits 0
- `python3 -I tools/audit/seat/ci_rerun.py --self-test`: `19 checks, 0 failed`; `21 checks, 0 failed` at the round-2 head
- `python3 -I tools/audit/seat/ci_pause.py --self-test`: `28 checks, 0 failed`
- `python3 -I dev/audit/rca/inherited_red.py --self-test`: `OK`
- `bash tools/pr/prepr.sh --self-test`: `588 passed, 0 failed` (main's merged prepr changes add its cases). At the round-2 head, run alone: `591 passed, 0 failed`. Its stderr line `eval: line …: syntax error: unexpected end of file` also prints on an export of `e648b60aae`, so it predates this branch.

Gate and ratchet, at `050dd5b31e` (closure select and structure re-run at `c85da324f8`, same output):
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: FULL -- every test script runs, nothing is scoped out.` (`reason: tests/closure.py changes the gate itself`). Under `fixer.md` step 5 a FULL diff is left to CI, not reproduced; prepr ran scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`).
- `tests/entities.py`, as recorded by `tests/derive_closures.sh --single tests/entities.py`: `ALL 2865 ENTITY CHECKS PASSED`. Null control: the recording taken before `tests/closures.json` held `ci_rerun.py` read `1 of 2865 ENTITY CHECKS FAILED` on `every tracked file is either measured or deliberately classified [these force the FULL suite when touched: tools/audit/seat/ci_rerun.py]`, and the one before `INERT_EXCEPT` named it was refused by `closure.py merge` with `files on the INERT list are actually read by tests: tools/audit/seat/ci_rerun.py`.
- `python3 -I tools/policy/agreement_py.py --restore`: `25 closure file(s), 25 covered by the wave-script restore list, 0 missing` (the opener's run at `8bc7129789` read `24 covered … 1 missing`).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (and at the round-2 head)
- No new tracked file, so nothing needs classifying.

Carry 0 and Carry 1 (stale budget key), checked with `node tools/policy/policy_lint.mjs --budgets`:
- `tools/audit/README.md` caps the live `dev/audit/README.md`. It prints `dev/audit/README.md 315 321 6052 6059 key tools/audit/README.md`.
- That is the file's designed keying rule: `policy_budgets.json` `_keys` says "A moved file's caps are keyed at its OLD path", read through `tests/layout.json` `retired` (`tools/audit/README.md` -> `dev/audit/README.md`).
- Re-keying the caps to the live path would orphan them, because `canon()` measures the file at the old spelling.

Carry 2 (census directory):
- `dev/audit/README.md` already names the file, `dev/audit/rounds/round10/protection-census/CENSUS.md`.
- That file is excluded at `dev/governance/config/corpus_excluded.json` (`excluded`), and `policy_lint.mjs`'s named-docs check prints nothing.

## Red checks

`tests / nightly-status` (`nightly-status`) may stand red on main at the base this branch was computed against; it is answered here.

- `tests / nightly-status` (`nightly-status`) reports the last scheduled run's conclusion on `main`, not this pull request; it executes nothing this diff changes. No cheaper detector exists than the check that already fired; its standing cost is one beat per batch.

## Forward-carry

- Carry 0 and Carry 1 (R11-CARRY-POLICY-BUDGETS: a cap keyed on the removed `tools/audit/README.md`): the measurement is under `## Figures`. Carry: dismissed: the old-path key is `policy_budgets.json`'s documented keying rule, `--budgets` prints the live path with its key, and `policy_lint.mjs` reports no orphan at `e648b60aae`.
- Carry 2 (README cites the census directory, not `CENSUS.md`): Carry: dismissed: `dev/audit/README.md` cites `dev/audit/rounds/round10/protection-census/CENSUS.md`, which `corpus_excluded.json` excludes, and the named-docs check is silent at `e648b60aae`.

## Friction

none


## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


