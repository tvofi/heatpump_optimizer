R11-CLOSEOUT-POLICY-FRICTION: the eight governance-cron friction keys of round 11's closeout, each re-derived at the merge base `e648b60aae` with the command its issue body names, plus the three carries absorbed from R11-CARRY-POLICY-BUDGETS. Two keys get a repair, both from a merged RCA under the orchestrator's ruling (mandate 6893738184): #3656 wires P-R11-CIRED-INHERITED into `bus.sh` dispatch, `ci_rerun.py` and `ci_pause.py`, and #3314 re-lands rules A and B of P-R11-MUTATION-VACUOUS in `prepr.sh` step 7d. The other six are disposed with their measured evidence, and none of them gets new instrument work.

Issues disposed (the roster group lists them under `issues` with `fixes` empty, so none is closed by keyword; each closes by its disposition below): #3313, #3314, #3369, #3637, #3656, #3706, #3922, #3961.

Dispositions (`delivery-status-tracking.md`):
- #3656 `ci-red`: **repaired, which changes future PR heads, not the keying rule.** A `pull_request` run tests the head merged with main as it stood when the run was created, and `rerun-failed-jobs` keeps that merge commit. So a head whose red is main's own red is re-run into the same red (`dev/audit/rca/R11-CIRED-INHERITED.md` sections 3 and 8). `dev/audit/rca/inherited_red.py`, which was in the tree but wired nowhere, now gates the three POST/dispatch sites:
  - **`bus.sh dispatch`, a WAIT head:** `tip=red` holds the dispatch until the unit concludes. `tip=green` returns `REPAIR-OWED` (rc 5) naming a merge of `origin/main` (`remerge_main.sh`). An unread answer refuses, because an unread head is never CLEAR.
  - **`bus.sh dispatch`, a RED head that is not INTRODUCED:** the existing `REPAIR-OWED` line also names the inheritance.
  - **`ci_rerun.py` and `ci_pause.py` resume:** they POST nothing on `INHERITED` or `UNREAD`. `ci_pause.py` drops the record on `tip=green` and keeps it otherwise.
  - The merge decision (`required`) is unchanged, and no new refusal class is added.
- #3314 `mutation-vacuous`: **repaired, which changes future PR bodies.** `unpinned_line()` gains rules A and B, rebuilt from the RCA's section 3 text because the `vacuous_probe.py` prototype is not in the tree. Rule C (LINE_REVERT) was already in `mutant_run.py` and in `fixer.md` step 2.
  - **Rule A** refuses a body sentence saying that a site in, from or inside `` `f` `` was deleted while the head still draws a changed-line mutant in `f`.
  - **Rule B** refuses "pinned by mutation-autofix" on the one drawn site of a function that the body records as equivalent or surviving.
  - Each refusal prints its repair.
  - `body_push`'s predictor, which the RCA also names, runs prepr and inherits the narrowing.
- #3706 `tools/audit/briefs/fixer.md`: **the keying-defect premise is refuted, so there is nothing to repair.** `tests/layout.json` maps `dev/governance/roles/fixer.md` to its old path, and `canon()` (`tools/policy/counts.mjs`) returns that OLD spelling. So `tools/audit/briefs/fixer.md` is the canonical key for the live fixer contract and not a split key. The count is real friction cited against that contract (the `#2221` block of `tests/entities.py` pins the mapping).
- #3369 `other (untaught) (family)`: **stays open as the standing drift signal.** `dev/audit/rca/R11-CARRY-UNTAUGHT-KEYING.md` section 4 records the refusal: a keying change moves nothing and teaching words was refused, so its cost is zero and nothing is built.
- #3637 `introduced-red`, #3961 `head-moved (rework)`, #3313 `class-open`, #3922 `tests-red`: **counts re-derived and recorded below; each issue stays open for its round-end family analysis** (`defect-root-cause.md`, "machinery friction is counted by family … and analysed per family at round end"). No merged RCA names a cause for introduced-red, class-open or tests-red. `dev/audit/rca/R10-RCA-HEADMOVED.md` covers rework through round 10 only. Under the ruling, no new instrument work starts here.

Policy: no seat brief changes. Section 8's interim brief text ("before any `rerun-failed-jobs` of a PR run, run `inherited_red.py`") was an overlay until the wiring landed, and this PR lands it. A sweep of `dev/governance/**`, `.claude/skills/**`, `.claude/workflows/**`, `CLAUDE.md`, `AGENTS.md` and `tools/audit/seat/instruments/*.md` for `rerun-failed-jobs|rerun|re-run|ci_rerun|ci_pause` finds no sentence telling a dispatch, relay, merge or steward seat to re-run CI by hand. Every hit describes the train's own re-run or restricts one (`ci_pause.py.md`: "When: only through the train"). The instrument docs `bus.sh.md`, `ci_rerun.py.md` and `ci_pause.py.md` describe the new hold.

Alternatives: moving `inherited_red.py` into `tools/audit/seat/` would put its self-test in the instrument lane. It stays at the RCA's path because the ruling names that file, and the move would re-point RCA prose and closures for no behaviour change.

## Head

`8bc7129789fa89bde59e3d50ad4ed7464b3465b4`, on merge base `e648b60aaeb6c4bd77fcbc8c9ecd2e235413c25e` (origin/main at `2026-12-03`; `git merge-tree --write-tree origin/main HEAD` reports no conflict).

## Mutation proof

- `python3 tools/audit/seat/mutant_run.py --probe --diff e648b60aae...HEAD --mutant 'tools/audit/seat/ci_rerun.py:148 LINE_REVERT' --cmd 'python3 -I tools/audit/seat/ci_rerun.py --self-test'`: `PROOF tools/audit/seat/ci_rerun.py:148 LINE_REVERT: killed by tools/audit/seat/ci_rerun.py, which the diff changed; green on the head and on an inert edit`
- The predicate, not the tail: the same probe with `--cmd 'python3 -I tools/audit/seat/ci_pause.py --self-test'` prints three lines:
  - `PROOF tools/audit/seat/ci_pause.py:244 GUARD_OFF: killed by tools/audit/seat/ci_pause.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/audit/seat/ci_pause.py:248 GUARD_OFF: killed by tools/audit/seat/ci_pause.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/audit/seat/ci_pause.py:244 CONST_SWAP: killed by tools/audit/seat/ci_pause.py, which the diff changed; green on the head and on an inert edit`
- `bus.sh` (the fix's revert, failing test first): with the six R11 cases added and the dispatch block unedited, `bash tools/audit/seat/bus.sh --self-test` printed `256 checks, 5 failed` (cases a to e). The sixth, the RED-plus-CLEAR null control, passed as it should.
- `prepr.sh` 7d (the fix's revert, failing test first): with the A and B cases added and `unpinned_line` unedited, `bash tools/pr/prepr.sh --self-test` printed `579 passed, 4 failed`, the four refusal assertions of A1 and B1. A hand mutant restored the pre-fix rule-A slice, which reads `$0` at offsets taken from the already-shortened lower-cased copy. Against the line "The check in `Long.Name.Here` and the guard in `m.py` were deleted." it returned rc 0 (`disposes of all 1 site(s)`). The head returns rc 1 naming `` site in `m.py` ``. This case is now in the self-test.

## Null control

- `bus.sh`: WAIT with the inherited read CLEAR dispatches and records one entry, and RED with CLEAR prints a `REPAIR-OWED` line that does not mention inheritance. Every pre-existing dispatch case runs with the stub answering CLEAR and still passes (`256 checks, 0 failed`).
- `ci_rerun.py`: the existing live-POST case with CLEAR injected POSTs exactly `repos/tvofi/heatpump_optimizer/actions/runs/<latest_failed>/rerun-failed-jobs` (`19 checks, 0 failed`).
- `ci_pause.py`: `head clears -> rerun-failed-jobs on each recorded run` and `a leftover record is resumed at the next train's start` pass with CLEAR (`28 checks, 0 failed`).
- `prepr.sh` 7d has three null controls, each rc 0:
  - a "deleted" sentence for `other.py`, a file with no drawn site;
  - the same equivalent-mutant body with the site disposed "pinned by a value check";
  - two drawn sites in one function, so it is not the one drawn site.
  - All existing 7d cases pass (`584 passed, 0 failed`).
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

Self-tests at the head:
- `bash tools/audit/seat/bus.sh --self-test`: `256 checks, 0 failed`
- `python3 -I tools/audit/seat/ci_rerun.py --self-test`: `19 checks, 0 failed`
- `python3 -I tools/audit/seat/ci_pause.py --self-test`: `28 checks, 0 failed`
- `python3 -I dev/audit/rca/inherited_red.py --self-test`: `OK`
- `bash tools/pr/prepr.sh --self-test`: `584 passed, 0 failed`. Its stderr line `eval: line …: syntax error: unexpected end of file` also prints on an export of `e648b60aae`, so it predates this branch.

Gate and ratchet:
- `python3 tests/closure.py select --diff e648b60aae`: `MODE: SCOPED -- 2 script(s) run, 36 scoped out`. Both scripts run with `PYTHONPATH=tests/hastub` at `8bc7129789`:
  - `tests/doc_claims.py`: `ALL 449 checks PASSED`.
  - `tests/entities.py`: `ALL 2865 ENTITY CHECKS PASSED`. At `0e5d03b837` it read `1 of 2865 ENTITY CHECKS FAILED`, on the bare-array scan of rule B's unparenthesised `case` arms inside `$(...)` (bare_array rule 2, bash 3.2). Commit `8bc7129789` parenthesises them.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`
- No new tracked file, so nothing needs classifying.

Carry 0 and Carry 1 (stale budget key), checked with `node tools/policy/policy_lint.mjs --budgets`:
- `tools/audit/README.md` caps the live `dev/audit/README.md`. It prints `dev/audit/README.md 315 321 6052 6059 key tools/audit/README.md`.
- That is the file's designed keying rule: `policy_budgets.json` `_keys` says "A moved file's caps are keyed at its OLD path", read through `tests/layout.json` `retired` (`tools/audit/README.md` -> `dev/audit/README.md`).
- Re-keying the caps to the live path would orphan them, because `canon()` measures the file at the old spelling.

Carry 2 (census directory):
- `dev/audit/README.md` already names the file, `dev/audit/rounds/round10/protection-census/CENSUS.md`.
- That file is excluded at `dev/governance/config/corpus_excluded.json` (`excluded`), and `policy_lint.mjs`'s named-docs check prints nothing.

## Red checks

none

## Forward-carry

- Carry 0 and Carry 1 (R11-CARRY-POLICY-BUDGETS: a cap keyed on the removed `tools/audit/README.md`): the measurement is under `## Figures`. Carry: dismissed: the old-path key is `policy_budgets.json`'s documented keying rule, `--budgets` prints the live path with its key, and `policy_lint.mjs` reports no orphan at `e648b60aae`.
- Carry 2 (README cites the census directory, not `CENSUS.md`): Carry: dismissed: `dev/audit/README.md` cites `dev/audit/rounds/round10/protection-census/CENSUS.md`, which `corpus_excluded.json` excludes, and the named-docs check is silent at `e648b60aae`.

## Friction

none
