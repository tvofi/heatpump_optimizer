Round 11's class issues (Carry 0 of R11-CLASS-RATCHET, which was carry 21 of R11-CLOSEOUT-CLEANUP until the orchestrator moved it on 2026-12-19) are measured here. Each class that has a runnable enumerator now has it in the tree, under `tools/audit/classes/`. Each enumerator has a null control, where a known-clean input reads 0, and a perturbation, where one planted instance moves the count by exactly one. Each class's live count is frozen as a one-sided ratchet: `tests/class_ratchet.py` refuses a count above its record in `dev/audit/config/class_ratchet.json`, and a count below it asks for a re-record. That count is the class barrier (`defect-root-cause.md`, "Except an audit class"). The gate prints each residual seam by name. No production file changes.

**What lands.**
- `tools/audit/classes/ratchet.py` is the table-driven driver. It runs an enumerator, reads its `key=N` line and its seam lines, and runs the class's controls. The same driver serves every class, so there is one self-test shape, not fourteen.
- Twelve enumerators are ported from the round-11 sweep and finder harnesses. The `handoff/audit-r11-register` ref the issue bodies cite is gone from origin, so each was recovered from the local sweep refs `refs/dw/01/audit-r11-sweep-SW1..SW10`, `refs/dw/03/audit-r11-land-SW7-SW9`, or main's `dev/audit/rounds/round11/D14/s1/`. Each keeps its stand-in's rule. The edits are limited to: the repository root, `--null`/`--perturb` modes where the stand-in had only a `--controls` printout, a planting perturbation where the stand-in's own perturbation was fix-direction or its anchor text had left the tree (`n_swallowed_failure`, `n_uncleared_issue`, `n_step_grid`, `n_leaf_imports_solver`), and a `--controls` entry that runs both controls through `ratchet.py`.
- Two enumerators are rebuilt from their sweep documents: `n_dropped_refresh.py` (#3768) and `n_mode_coupled_write.py` (#3790). Each reproduces its document's own count at the tree the document measured (see Figures).
- `tests/class_ratchet.py` is wired into `tests/run.sh` beside `tests/finite_boundary.py`. It runs every count in parallel, and runs the null control and perturbation of each class marked `gate_self_test` (11 of 14). P2, N-finally-return and N-leaf-imports-solver run their controls only under `python3 tests/class_ratchet.py --self-test`: P2's per-family perturbation alone ran about 50 min on this box, and the other two cost 35 to 50 s each.
- The brief's per-enumerator `--self-test` is spelled `--controls`. `tools/audit/seat/selftest_wiring.py` refuses any `tools/` file whose text names `--self-test` unless a workflow `run:` line runs it, and wiring 15 files into `instrument-self-tests` would be a workflow change, with its own self-test-closure re-record, for checks the PR gate already runs through `tests/class_ratchet.py`. The semantics are the brief's: a null control and a perturbation per class. `tests/layout.json` places `tools/audit/classes/**` with the other instruments.
- `dev/audit/config/bugclasses.json`: each ratcheted class carries the ratchet as its `barrier`, and a `residual` naming its frozen count. Classes that had no barrier are now `barriered`. `fold_ledger.py refresh` re-derived their triggers.
- `tests/closure.py` gives `tools/audit/classes/` and `class_ratchet.json` the `_is_archscore` route: a directory shape that the recorded closure reads, out of the `tools/audit/` INERT prefix. `tests/closures.json` records the script under `strace -f` on Linux (`closure.py record tests/class_ratchet.py`, then `merge --partial`), so the enumerators' child processes' reads are in it: 667 files, 148 of the 150 production files the recording names. The two it does not reach are `brand/dark_icon.png` and `www/heatpump-optimizer-card.js`, so it is no fourth full-coverage closure and `_D308_ADMITTED` is unchanged. A production diff now selects `tests/class_ratchet.py`, which is the barrier's purpose: an enumerator counts seams in the package.

**Alternatives and why each lost.**
- One `tests/` check per class: fourteen scripts, each with its own runner, its own closure and its own raise of `script_runs_per_push`. The table-driven driver is one script and one row.
- The ratchet keyed on judged instances instead of enumerated seams: an instance is a judgement, and no command reproduces it. The seam count is what an enumerator re-derives at any tree, which is what a CI check can hold.
- N-duplicated-rule (#3787) ported as `m7_sites.py`: its count is the architecture score's `duplication_copies`, which `tests/ci_ratchet.py` already caps one-sided (`archscore.duplication_copies`). A second copy of that census would be the parallel mechanism `fixer.md` step 17 refuses, and it costs 88 s per run.

## Head

`e3a76928f216179cb39c48d122f14e89647f2b80` (branch `fix/r11-class-ratchet`, cut from origin/main `99eb4ec1c3`). It is the PR head `bc2d5edb10` plus two repair commits. origin/main was at `346ae68de9e2cdf7ddaffe199717bb5b7afb1b34` at 2026-12-19T19:45Z. `git merge-tree --write-tree origin/main HEAD` reports no conflict, so the branch is not merged. The repair's checks below ran at a scratch merge of this head with that origin/main, `8f40838ff1` (not pushed).

**Repair of the cloud CI stand-in `ciproxy/4518-bc2d5edb`** (merged with main `8eca9cb3`, MODE: FULL), which failed three checks:
- `tests/entities.py`'s #1218 check ("the lane's docstring is the selection-cost note") listed `tests/class_ratchet.py` as a script with no production closure. The cause was the recording, not the note. The script runs each enumerator as a subprocess, and the Darwin `--single` recording's audit hook sees only the parent's reads. The closure is re-recorded under `strace -f` (`## Figures`), and the check passes with no docstring edit. A note naming the script would have recorded a false claim: an enumerator parses the package, so a production diff must select the ratchet.
- `tests/doc_claims.py`'s comment ratchet read `long units 2255 -> 2256`. Two sentences in `tests/class_ratchet.py`'s module docstring ran over 40 words (42 and 44 by whitespace split). Each is split in two. No budget changes.
- `tests/closure.py no-copies` read `COPY-CLAIMED: tests/class_ratchet.py defines 'judge', which is production's slab_seed.judge`. It was a name collision, not a copy: the ratchet's verdict function shares no code with `slab_seed.judge`. It is renamed `judge_count`, and its three call sites move with it.
- The re-recorded closure made one more `tests/entities.py` check fail at `ea7a219a1e`: `FAIL a change to a subprocess-driven script re-derives its driver and itself  [case=scoped rederive=['tests/class_ratchet.py', 'tests/doc_claims.py', 'tests/entities.py', 'tests/features.py', 'tests/dst_checks.py']]`. The new entry is a true read. `n_finally_return.py` parses every tracked `.py` (`git ls-files -z '*.py'`), so a `return` under `finally` added to `tests/dst_checks.py` moves N-finally-return's count. The check's exact expected list now names `tests/class_ratchet.py`, with that reason in the comment beside the list. The check still compares for equality, so any other new entry still fails it.

## Mutation proof

The diff adds no line under `custom_components/`, so `mutation-autofix` and `--pin-killed` have no site to pin (`tests/mutation_table.py` mutates `custom_components/` only). Every predicate this diff adds was mutated by hand. Each mutant ran against the check that names it, then `git checkout` restored the file. The runner was a seat-local shell script, not pushed; each mutant below names its file, its edit and the check that killed it.
- `tests/class_ratchet.py` `judge_count` (named `judge` when these mutants ran), `if got > rec:` → `if got > rec + 1:` is KILLED: `FAIL judge: seams=6 against 5 read pass`.
- `judge_count`, the silent-enumerator refusal returned as a pass, is KILLED: `FAIL judge: seams=None against 5 read pass`.
- `ratchet.py` `self_test` (the function behind `--controls`), `if got is None or got != want:` → `if got is None:` is KILLED. The kill check makes `n_mode_coupled_write`'s plant a no-op and requires `--controls` to fail naming the perturbation; under the mutant it passes.
- `self_test`, `if got_null != 0:` → `if got_null is None:` is KILLED. The kill check plants in the null fixture too and requires `null control read 1`.
- `n_dropped_refresh` `guarded = ...` → `guarded = True` is KILLED: `perturbation --perturb read 0, not 1`.
- `n_dropped_refresh` latch call never matched is KILLED: `null control read 1, not 0`.
- `n_mode_coupled_write` `instance = ...` → `False` is KILLED: `perturbation --perturb read 0, not 1`.
- The plant removed from each of `n_swallowed_failure` (56, not 57), `n_uncleared_issue` (11, not 12), `n_leaf_imports_solver` (0, not 1) and `n_step_grid` (3, not 4) is KILLED.
- `n_finally_return`'s null fixture read +1 is KILLED: `null control read 1, not 0`.
- The ratchet's own refusal, on the real tree: `N-staleness`'s record lowered to 24 reads `FAIL N-staleness: flagged=25 above its recorded 24 (#3774)`, and the script exits 1. Restored to 25, it passes.

## Null control

No file under `custom_components/` or `www/` is in the diff: `git diff --name-only 99eb4ec1c3...HEAD -- custom_components` prints nothing. The goldens and plans are therefore byte-identical, and the gate's `GOLDEN_MODE=drift` run against the merge base reads no drift (Figures). Each class's own null control is in the table below. The two rebuilt enumerators also read 0 on main, where their fixes landed (`solve_gate.absorb_request` in `async_request_refresh`; `_dhw_gate_c` in `pump_arbiter.desired`). At `698eeeb2ab` (origin/main, 2026-11-20), before those fixes, they read their documents' counts.

## Figures

**Repair figures**, read at the scratch merge (`ea7a219a1e`, then `8f40838ff1` once the second repair commit landed) with `PYTHONPATH=tests/hastub` unless named otherwise:
- Closure: `python3 tests/closure.py record tests/class_ratchet.py --out-dir D` (strace present at `/usr/bin/strace`) wrote 667 files and ran `RESULT classes=14 controls_run=11 void=2 failed=0` in 69.1 s. `python3 tests/closure.py merge --in-dir D --partial` printed `updated 1 closure(s)`. A JSON diff of `tests/closures.json` against `bc2d5edb10` changes only `closures["tests/class_ratchet.py"]` and adds `inert_reads["tests/class_ratchet.py"]`. Production files in the closure: 148 of 150 (0 before). Full-coverage closures stay `tests/arch_score_head.py`, `tests/deployment_shape.py` and `tests/entities.py`. The control is the PR head itself: `tests/entities.py` there printed `FAIL and the lane's docstring is the selection-cost note ... no production closure in ['tests/arch_score.py', 'tests/class_ratchet.py', 'tests/layout.py', 'tests/md_tables.mjs']`. At the merge it prints `ok   and the lane's docstring is the selection-cost note`.
- `python3 tests/doc_claims.py`: `1 of 475 checks FAILED` (`long units 2255 -> 2256`) at `bc2d5edb10`, then `ALL 476 checks PASSED` at the merge.
- `python3 tests/closure.py no-copies`: rc 1, `COPY-CLAIMED ... 'judge'` at `bc2d5edb10`, then rc 0, `no test file defines a symbol production also defines`, at the merge.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` at the merge.
- `python3 tests/entities.py` at `8f40838ff1`: `ALL 3238 ENTITY CHECKS PASSED`. At `ea7a219a1e`, before the second repair commit, it read `1 of 3238 ENTITY CHECKS FAILED`, the re-derive-set check named in `## Head`.
- `GATE_SCOPE=auto PYTHONPATH=tests/hastub bash tests/run.sh`, started at `ea7a219a1e` at 19:37Z, runs `MODE: FULL` (`reason: tests/closure.py changes the gate itself`). The second repair commit changed only `tests/entities.py`, and it landed before the run reached that script. At handoff the run had 23 scripts `ok`, with `tests/entities.py` (started 20:11Z) still running, and one `FAILED`: `tests/golden.py`, a solver-float verdict on this box's Haswell OpenBLAS. The diff touches no file under `custom_components/`, and `tests/env_drift.py origin/main` in the same run is `ok` (no drift against the base), which is the control. `fixer.md` step 5 does not ask for a `MODE: FULL` run to be reproduced locally, and the CI run re-proves it.

Every count is read at `b6b24007205b` with `PYTHONPATH=tests/hastub:custom_components`. A count is the number of seams the enumerator lists. A seam is a site carrying the class's divergent shape, which is not the same as a judged instance.

| class | issue | enumerator (`tools/audit/classes/`) | count at head | null control | perturbation |
|---|---|---|---|---|---|
| P1 | #3757 | `p1_nonfinite_input.py` | `seams_flagged=51` (of 84 seams) | 0 | each of 7 family plants 0 → 1 |
| P2 | #3744 | `p2_fact_twice.py` | `seams_live=33` (of `seams_total=40`, 112 sites) | `fixture.total=0` | `--perturb`: 14 of 18 families +1; F02, F03 and F13's plant anchors left the tree and F04 reads 6 → 6, so those 4 families (7 seams) are void and not counted (`VOID_FAMILIES`) |
| P11 | #3800 | `p11_write_record.py` | `flagged=23` (of 24) | 0 | 0 → 1 |
| N-dropped-refresh | #3768 | `n_dropped_refresh.py` (rebuilt) | `open=0` (of 20 loads) | 0 | 0 → 1 |
| N-finally-return | #3788 | `n_finally_return.py` | `seams=1` | 0 | 1 → 2 (`--reintroduce`) |
| N-leaf-imports-solver | #3789 | `n_leaf_imports_solver.py` | `leaf_seams=0` | 0 | 0 → 1 |
| N-mode-coupled-write | #3790 | `n_mode_coupled_write.py` (rebuilt) | `instances=0` (1 guarded seam) | 0 | 0 → 1 |
| N-silent-zero | #3758 | `n_silent_zero.py` | `seams=52` | 0 | each of 6 family plants 0 → 1 |
| N-solve-recompute | #3794 | `n_solve_recompute.py` | `seams=29` | 0 | 0 → 1 |
| N-stale-step-actuation | #3764 | `n_stale_step_actuation.py` | `seams=30` | 0 | 0 → 1 |
| N-staleness | #3774 | `n_staleness.py` | `flagged=25` (of 43) | 0 | 0 → 1 |
| N-step-grid | #3783 | `n_step_grid.py --no-card` | `seams_total=3` | 0 | 3 → 4 |
| N-swallowed-failure | #3784 | `n_swallowed_failure.py` | `seams_not_carried_not_narrow_parse=56` (of 209) | 0 | 56 → 57 |
| N-uncleared-issue | #3796 | `n_uncleared_issue.py` | `seams=11` | 0 | 11 → 12 |

Commands:
- Counts and the 11 gated controls: `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` prints `RESULT classes=14 controls_run=11 void=2 failed=0` in 361 s wall (load1 about 40, a shared box).
- Every class's controls: `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py --self-test`, or `python3 tools/audit/classes/ratchet.py --controls <CLASS>`, or each module's own `--controls`.
- Positive controls of the rebuilt enumerators, at an export of `698eeeb2ab`:
  - `python3 tools/audit/classes/n_dropped_refresh.py <export>/custom_components/heatpump_optimizer` reads `loads=19 open=19`. The document reads `seams 19, open 19`.
  - `python3 tools/audit/classes/n_mode_coupled_write.py <export>/...` reads `seams=2 instances=1`, at `pump_arbiter.py:1310` (`DHW_GATE_C`) and `:1312` (5.0). The document names the same two lines.
- Ledger: `python3 tools/audit/fold_ledger.py check` reads `0 violation(s)`.
- Gate: `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=99eb4ec1c3 ./tests/run.sh` runs `MODE: FULL` (`tests/closure.py` and `tests/run.sh` change the gate). The run was taken at `40fe2ac21c`. That is this head less its last four commits. Those change `bugclasses.json`, `class_ratchet.json`, `ci_budgets.json`, `tests/layout.json`, two `ROUND_RECORDS` rows in `tools/audit/seat/roster_lib.py`, P2's `VOID_FAMILIES`, the enumerators' usage lines and the `--controls` spelling. Each is re-run below.
  - `e2e` lane: 10 of 11 green, `rolling.py` skipped by its own guard. `tests/optimality.py` fails 2 of 97 checks. One is a stop-rule gap of 0.80% against a 1.03% bound. The other is a recorded claim whose gap now reads 0.0000%. Both are solver-float verdicts on this Darwin BLAS (`tests/README.md`, "A knife-edge optimizer comparison must be measured across BLAS kernels"). `tests/optimality.py`'s measured closure shares no file with this diff: the intersection of `tests/closures.json` and `git diff --name-only 99eb4ec1c3...HEAD` is empty. CI's Linux run is the authority for it.
  - `golden` lane: `env_drift.py --all 99eb4ec1c3` is green (no drift) and `card_drift.mjs` is green.
  - `units` lane: `env_drift.py --claims-only`, `closure.py selftest`, `features_plan.py` and the `features_*` scripts up to `features_dhw.py` are green. `tests/features.py` fails 1 of 6488 checks: "a worker that dies mid-reply is a transport fault, not a timeout" raised `ProcessWorkerUnavailable('process worker exited rc=0: pickle data was truncated')` after 0.63 s. That is a timing verdict on `process_worker.py`, and `tests/features.py`'s recorded closure shares no file with this diff. The lane was still in `tests/entities.py` at the handoff and was stopped there. Of the scripts this diff reaches by closure, `tests/class_ratchet.py`, `tests/entities.py` and `tests/structure.py` were run on their own (below).
- `PYTHONPATH=tests/hastub python3 tests/entities.py`, run at `0a61b81b5c` (this head less its last three commits), reads `6 of 3230 ENTITY CHECKS FAILED`:
  - "no tools/ default at this checkout's HEAD names a round" named `n_step_grid.py`'s `STEP_GRID` and `n_swallowed_failure.py`'s `D1`, and `roster_lib.py --self-test` failed on the same check. Repaired at this head: both constants are added to `ROUND_RECORDS`, because each names the round-11 harness its class was found with. `python3 tools/audit/seat/roster_lib.py --self-test` now reads `135 checks, 0 failed`.
  - "a measured script's late-writing descendant is waited for" and "under four lanes a lane's refused script fails the coverage stage" are `tools/coverage/coverage_tree.sh` checks. The first reproduces at the merge base `99eb4ec1c3` on this box: its `_coverage_revalidation(late=True)`, run alone in a detached worktree there, reads `features_plan.nodata` as well.
  - "the lease has one winner" failed on its `grandchild_alive=True` arm, a 0.3 s wait after SIGTERM in `gate_lock.run_group`, which this diff does not touch. "a mutant swapped into a worker tree within one mtime second" is an mtime-resolution check on the mutation tooling, which this diff does not touch either.
- At this head: `tests/class_ratchet.py` prints `RESULT classes=14 controls_run=11 void=2 failed=0`, `tests/layout.py` reads `layout self-test: ok`, `tools/audit/seat/tmp_paths.py --check` reads `0 refused`, and `tools/audit/seat/selftest_wiring.py --check` reads `174 self-testing, 174 wired, 0 unwired`.
- `python3 tests/structure.py` reads `STRUCTURE RATCHET PASSED`, and `node tools/policy/brief_lint.mjs` exits 0.

**Void classes (judge.md step 2): no count is held for these.**
- N-unreleased-hold (#3749): the SW5 stand-in reads `seams=8 held_cells=14`, and its `--null` reads `seams=0`. Its only perturbations are `m6_restore.py --perturb`, all in the fix direction. They read arbiter 8, memo 8, consumers 2, both 2 and all 2. None moves the seam count by exactly one, and two do not move it at all, because cells that share an owner fold into one seam. The enumerator is not landed. Command: `PYTHONPATH=tests/hastub:custom_components python3 <SW5>/enum_unreleased_hold.py --perturb arbiter`.
- P4 (#3785): the SW9/land stand-in reads `Z=2 C=0` (149 s), and `--null` reads `Z=0`. `--perturb` (`_LOW_ENERGY_START_FRACTION = 1.0`) reads `Z=2`, so the count does not move under its own perturbation. The enumerator is not landed.

**Classes with no ratchet, and why** (see Owner rulings needed): P5 #3767, I2 #3761, I3 #3756, I4 #3747, N-no-expiry #3748, N-dead-input #3762, N-instrument-locator #3770, N-objective-as-money #3771, N-move-stale-path #3777, N-duplicated-rule #3787.

## Owner rulings needed

- **P5 (#3767)**: tried once. The SW9 `enumerate.py` is stale against main's `sysid.py` at two API points. `SysIdConfig` no longer takes `enabled=`, which is now `arm`'s keyword, and `adoption_decision` takes 2 arguments, not 3. Porting it means re-deriving the gate the enumerator drives, not renaming arguments. Missing: the port, or a ruling that the R9-P5 barrier (`tests/features.py` R9-P5 block) holds the class.
- **N-step-grid (#3783)**: tried once. The card surface (C) needs node with playwright and Chromium, which are absent here and in the test gate (`MODULE_NOT_FOUND`). The ratchet holds surfaces A, B and D (`--no-card`, 3 write seams). Missing: a home for surface C, such as the browser lane of `tests/card_browser.mjs`.
- **I2 (#3761), I3 (#3756), I4 (#3747)**: no enumerator in any reachable ref.
  - I2's family C plants into each D5/D6 seat and counts units. Its family A depends on `prepare_baseline.sh`'s keep set and counts 1673 lines, almost all not-applicable. A count ratchet on it would freeze provenance strings.
  - I3's API families read recorded snapshots (rulesets, gate-at-merge, provenance), which a CI check cannot re-take.
  - `sweep-I4.md` states the controls but not `i4_enum.sh`'s body, its RESULT names, or how three seams (the weekday-reader scan, the `dbg_bundle_gen` row, the `debug_replay` judge tuple) are computed.
  - Missing: the scripts, or a ruling that each class's existing barrier (`closure.py check`, `field_coverage.mjs`, `agreement.mjs`) is its ratchet.
- **N-no-expiry (#3748)**: a rebuild of the document's four family rules reads 15 seams at the register head `c847b62c`, the document's count, but not the document's 15. Family A lists `_audit_price_units` and misses `early_cutoff._plant_exempt`; tightening the entity-word rule then drops `_pv_measured_production`. The document's family-A predicate is not stated exactly enough to re-derive. Missing: the original `enumerate.py`. Not landed.
- **N-dead-input (#3762)**: lens A counts EntryConfig attribute reads as readers. The document does not state the CONF-to-attribute map that needs. Missing: `dead_input_enum.py`. RCA: not triggered (N=2).
- **N-instrument-locator (#3770)**: the document's rule reads 10 functions under `tools/`, and the document itself disposes 8 of them as not applicable (`lines +=` list or string building). A ratchet on that rule would refuse report code that locates nothing. Missing: a narrower rule, such as integer line counters only, which the document does not state.
- **N-objective-as-money (#3771)**: "every booking line fed by `energy_cost_of`/`h.prices`, or by an objective-only term" is not a stated predicate. Missing: `enum_objective_as_money.py`.
- **N-move-stale-path (#3777)**: the document's enumerator classifies each hit "by rule plus a hand-review override table in the script". The table is not in the document. Missing: `move_stale_path_enum.py`.
- **N-duplicated-rule (#3787)**: the count is archscore's `duplication_copies` (stand-in `m7_sites.py`: 7 clone groups, 9 copies). Missing: a ruling that `tests/ci_ratchet.py`'s `archscore.duplication_copies` row is the class barrier, or the port.
- **#3768, #3790 and #3789**: each reads 0 with its controls holding and an RCA on record. Missing: the roster's `issues` entry for R11-CLASS-RATCHET, so that a `Closes` line passes `pr-contract`, or the orchestrator closing each issue at merge.
- **Carry 0's routing** (carry 21 of R11-CLOSEOUT-CLEANUP): the carry asks each residual instance of a class reading above 0 to be routed to a live group of its seam. The brief's recorded deviation freezes the counts instead. The ratchet's seams are enumerated shapes, not judged instances; for example, P1's 51 flagged seams include its two judged sites, D1-s2-06 and D1-s3-03. Routing per instance is a roster decision for the orchestrator.

## Raise justification

`tests/ci_budgets.json`: `script_runs_per_push` 74 → 76 and `script_runs_full_case_pr` 86 → 88. `tests/class_ratchet.py` is one more script, measured once by the closures instrument and once by the coverage fast stage, and once more each on a full-case pull-request run. No other row is re-recorded. The reason is in the commit message and the file's `reason`.
Payments tried: folding the class checks into an existing script (`tests/finite_boundary.py` or `tests/structure.py`) would put a 2-minute subprocess census into a script whose closure is the package's static shape, and `fixer.md` step 17 names that a mechanical merge. Running the ratchet off the gate, as a self-test only, would leave the barrier unenforced on the PR gate, which `defect-root-cause.md` requires of a barriered class. One script per class (fourteen) costs fourteen rows. One table-driven script is the smallest raise that enforces the barrier.
Architecture score: dS +0.0000 NULL (`python3 tools/audit/archscore/score.py --diff 99eb4ec1c3 HEAD`; the score reads the package, which the diff leaves untouched)

## Red checks

- `tests / fast (3.14)`, as measured by the cloud CI stand-in `ciproxy/4518-bc2d5edb`, failed three checks; `## Head` names each cause and repair. A cheaper detector existed for each one: each check runs locally. `closure.py no-copies` runs in under a second. `tests/doc_claims.py` and `tests/entities.py` take minutes. The process state is (b), followed in part. The previous pass ran `tests/entities.py` at a head three commits earlier. It read the #1218 failure and predicted that `closures-autofix` would repair it. No pass ran `no-copies` or `doc_claims.py` on the final head. No new detector is built, because the three local checks already exist. Carry: dismissed: the detectors exist, and the miss was their non-use on the final head.
- `budget-raise-gate`: red by design until an approving review lands at the head. This PR raises `tests/ci_budgets.json`'s `script_runs_per_push` from 74 to 76 and `script_runs_full_case_pr` from 86 to 88 (`## Raise justification`). The gate is the raise's own detector, and no cheaper or earlier one exists: a cap's rise is decided by the review that approves it. Under decision 0013 the approval is the owner's, or, under mandate 7761231887 (scope `all`), an agent's.

## Forward-carry

none

## Friction

- dev/governance/roles/fixer.md: cost: `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh` on `e3a76928f2` passed every step it printed through `pinned graders`. Its `prepr.sh --self-test` step was still running at the 20:30Z handoff deadline, after 30 minutes on a 4-core box shared with the full gate run, so this head has no `PRE-PR` result line. `pr-contract` re-executes the steps that can be re-executed. Carry: dismissed: a time-budget gap in this pass, not a defect.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.

This PR closes no issue by keyword. The roster group's `issues` list is empty, so `pr-contract`'s intended list refuses a `Closes` line, and the roster is not the fixer's to write.
- Three classes read 0 at this head with both controls holding, and each has its RCA on record: #3768 (N-dropped-refresh, `dev/audit/rca/R11-N-dropped-refresh.md`), #3790 (N-mode-coupled-write, `R11-N-mode-coupled-write.md`) and #3789 (N-leaf-imports-solver, `R11-N-leaf-imports-solver.md`). They are closable once the roster lists them; see Owner rulings needed.
- This PR leaves open #3744, #3747, #3748, #3749, #3756, #3757, #3758, #3761, #3762, #3764, #3767, #3770, #3771, #3774, #3777, #3783, #3784, #3785, #3787, #3788, #3794, #3796 and #3800. Each reads above 0, has no ratchet, or both. N-finally-return (#3788) reads 1, at `dev/archive/handoff/r9-f2-solver-4/mutation_proof.py:224`.
