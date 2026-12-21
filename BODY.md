Enforce record contracts and post `#3394` disposition lines from automerge paths.

Closes #4604
Closes #4606
Closes #4634
Closes #4637
Closes #4773

_Requested by **tvofi**_

Note: `R12-GOV-record-contracts` carries `owner_gate` because `.github/workflows/nightly.yml` is modified.

## Head

Measured at `91948937b7998dc44d7c19a8d1418bb8ac3bcaee` against `origin/main` `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`. Date: 2026-12-21T18:52Z.

Changes by issue:

- `#4604` (`D11-k2-12`, `N-silent-stop`): `.github/workflows/nightly.yml` (`record-autofix` `automerge` step) fetches `origin main` with masked basic auth and invokes `tools/audit/seat/record_beat.py "$NUM"` after HTTP 200 merge (pinned in `tests/entities.py` `_raf_job_ok`); `tools/audit/seat/selftest_absorb.py` invokes `record_merged` (via `Pass.record`, passing `GH_TOKEN` and `GIT_CONFIG_*` only through child `env`, never argv) after `merge_open` returns `merged `, logging `SELFTEST-ABSORB OWED record` without undoing the merge on failure; `tools/audit/seat/orchestrator_tick.py` `unrecorded()` removes `CAP_MERGES = 10` / `UNRECORDED_SCAN = 40` and `search/issues`, scanning `git describe --tags --abbrev=0 --match v* origin/main` through `origin/main` against one paginated read of `RECORD_ISSUE` comments using `record_beat.thread_holds`'s leading `Merged #<pr> ` + full 40-char SHA predicate.
- `#4606` (`D11-k2-26`): added `dev/audit/rca/R12-FRICTION-seat-identity.md` (covers both `seat-identity` and `fixer-identity`; `status: proposed`, pending owner ruling on canonical `user.name` `hpo-fixer` vs `tvofi`), `dev/audit/rca/R12-FRICTION-frugal-routing.md` (`status: refused`, external session-harness cap outside this repository), and `dev/audit/rca/R12-FRICTION-prepr-closures.md` (`status: refused`, 2026-11-15 scoped-prepr owner ruling in `fixer.md` step 5); registered all three in `dev/audit/config/bugclasses.json` `_rca`.
- `#4637` (`D11-k3-26`, `N12-unchecked-contract`): added `_rca_shape_violations()` (`RCA-SHAPE`) to `tools/audit/fold_ledger.py check` requiring each `_rca` entry's `process_state` to name a lettered `(a)`-`(d)` state (range `(a)-(d)` excluded) or declare `process_state` in `parts_missing`, `countermeasure` to be non-empty or declare `countermeasure`/`countermeasure_or_refusal` in `parts_missing`, and any existing `in_tree_home` doc to carry those lettered states plus a cause and countermeasure/refusal mention. Reconciled the 18 pre-existing `_rca`/doc seams in `dev/audit/config/bugclasses.json` (12 `BULK-*` entries populated from `RCA-BULK-1..4.md`, `BULK-3-1041-rerun` + 3 `unlettered` entries marked `parts_missing: ["process_state"]`), `dev/audit/rca/R11-N-confounded-learner.md` (`Process state: (c)`), and `dev/audit/rca/R9-RC2-bug5-reboot.md` (factual `## Landed record (#1641)` footer).
- `#4634` (`D11-k3-23`, `N12-unchecked-contract`): added AST-based `contract_defects()` and `contract_scan()` to `tests/harness_headers.py` (invoked inside `inline_scan()`'s child subprocess so the corpus stays INERT), checking all five `os.environ.setdefault(..., "1")` thread pins before any numeric/production import and non-docstring `thread_factor` + `RESULT ` emission for timing/memory scripts (`process_time`, `perf_counter`, `tracemalloc`, `ru_maxrss`, `process_time_ns`, `perf_counter_ns`). Frozen baseline violations (347 files) are grandfathered per exact defect key in `LEGACY_CONTRACT_EXEMPT`; fixed or deleted entries fail as stale exemptions.
- `#4773` (`R12-N12-unchecked-contract`): `N12-unchecked-contract` has no enumerator in `dev/audit/config/class_ratchet.json` (ADR-R12-029 condition 3). Both member fixes (`#4637`, `#4634`) land in this PR alongside the full sweeps of `dev/audit/rca/` + `bugclasses.json` `_rca` (`199` entries, `185` docs) and `dev/audit/harnesses/` + `dev/audit/rounds/round*/` (`1761` Python scripts).

## Mutation proof

`tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --cmd "python3 -I tools/audit/fold_ledger.py --self-test"`:

- `PROOF tools/audit/fold_ledger.py:356 GUARD_OFF: killed by tools/audit/fold_ledger.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/fold_ledger.py:359 GUARD_OFF: killed by tools/audit/fold_ledger.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/fold_ledger.py:363 GUARD_OFF: killed by tools/audit/fold_ledger.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/fold_ledger.py:365 GUARD_OFF: killed by tools/audit/fold_ledger.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/fold_ledger.py:367 GUARD_OFF: killed by tools/audit/fold_ledger.py, which the diff changed; green on the head and on an inert edit`

Built-in and hand mutants:

- `python3 -I tools/audit/seat/selftest_absorb.py --self-test`: `selftest_absorb self-test: 117 checks, 0 failed` (kills `merge_unrecorded`, `record_owed_silent`, `land_no_hold`, and the pre-existing mutants).
- Hand mutant (`orchestrator_tick.py` `unrecorded()` sliced to `got[:10]`): `HAND-MUTANT orchestrator_tick cap10 rc= 1` (killed by the 15-merge window test).
- Hand mutant (`tests/harness_headers.py` `pin_bad = True` disabled): `HAND-MUTANT harness_headers drop_pin_check rc= 1`.
- Hand mutant (`tests/harness_headers.py` `tf_bad` append disabled): `HAND-MUTANT harness_headers drop_tf_check rc= 1`.

Perturbation replay (`#4637`, `rca_shape_plant.sh` edits on a temp copy): `fold_ledger.py check` exited `1` with `11 violation(s)` (`RCA-SHAPE` on `R10-N-log-flood` `process_state`, `countermeasure`, doc, and `R11-N-wrong-law` `process_state`).

## Null control

- Baseline `#4604`: `31` merges since `v10.4.22`, `19` with `#3394` line, `12` missing (`6` `record/autofix`, `6` `handoff/selftest-absorb`). `orchestrator_tick.py --self-test`: `427 checks, 0 failed`, including 15-of-15 recorded merges flagging none and unreadable thread/tag reporting `UNREADABLE`.
- Baseline `#4606`: literal hits in `dev/audit/rca/**/*.md` and `bugclasses.json` were `0` for `seat-identity`, `frugal-routing`, `prepr-closures` (and `1` passing mention for `fixer-identity` in `R11-FRICTION-FIXER-MD.md`). After fix: all four match their new RCA docs and `_rca` entries.
- Baseline `#4637`: `fold_ledger.py check` printed `0 violation(s)` before the `RCA-SHAPE` arm and `18 violation(s)` after adding the arm before reconciling `bugclasses.json`/docs; after reconciling, `0 violation(s)` across `199` `_rca` entries.
- Baseline `#4634`: `contract_scan()` with empty `LEGACY_CONTRACT_EXEMPT` returned `347` violations over `1761` Python files; with the 347-entry frozen baseline table, `inline_scan()` returns `0`, while planted defect, single-pin omission, late pin, comment-only `thread_factor`, and stale exemptions each fail.
- `tests/entities.py` `_raf_job_ok` rejects `nightly.yml` without the `record_beat.py "$NUM"` call (`BEFORE nightly.yml edit: _raf_job_ok record_beat arm = False`).

## Figures

- `git describe --tags --abbrev=0 --match 'v*'` + `#3394` comment check at `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `TAG=v10.4.22 total_fp_commits=37 merges=31 with_3394_line=19 missing=12 comments_3394=1081`.
- `python3 -I tools/audit/fold_ledger.py check`: `86 classes, 1227 instances, 336 in-tree judge survivors (rounds [8, 10, 11]), 199 rca entries`, `0 violation(s)`.
- `rca_shape.py` baseline vs head: `records=182 no_cause=5 no_state=3 no_countermeasure=1 all_three=175` -> `records=185 no_cause=5 no_state=1 no_countermeasure=1 all_three=180` (`1` remaining `no_state` is unindexed `R11-CARRY-UNTAUGHT-KEYING.md`).
- `rca_register.py` baseline vs head: `rca_entries=196 unstated_state_not_declared_missing=18 rca_docs=182 unindexed_docs=59` -> `rca_entries=199 unstated_state_not_declared_missing=2 rca_docs=185 unindexed_docs=59` (`2` remaining are multi-cause `C-A (c)... C-B (d)...`).
- `tests/harness_headers.py` `contract_scan()` over `1761` Python scripts: `347` frozen legacy exemptions (`316` missing pin, `54` missing `thread_factor`/`RESULT`, `26` both, `3` timing scripts with `thread_factor` but no `RESULT ` string); `inline_scan rc=0 elapsed=22.78s`.
- `python3 -I tools/audit/seat/selftest_absorb.py --self-test`: `117 checks, 0 failed`.
- `python3 -I tools/audit/seat/orchestrator_tick.py --self-test`: `427 checks, 0 failed`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD`.
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok: every generated rule is the generated form of its source`.
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`.
- `python3 tests/closure.py select --diff origin/main`: `MODE: FULL -- every test script runs, nothing is scoped out.` (reason: `.github/workflows/nightly.yml`).

## Red checks

none — CI runs after handoff (`MODE: FULL` due to `.github/workflows/nightly.yml`).

## Forward-carry

- `R12-FRICTION-seat-identity`: canonical `user.name` (`hpo-fixer` vs `tvofi`) awaits tvofi's ruling before modifying dispatch/privacy helpers (`dev/audit/rca/R12-FRICTION-seat-identity.md`). Carry: dismissed: pending owner ruling on canonical user.name; recorded in `dev/audit/rca/R12-FRICTION-seat-identity.md`

## Friction

- `CLAUDE.md`: contradiction: `tools/audit/seat/cloud_dispatch.py` (`SEAT_NAME`) is `hpo-fixer` while local helpers (`ref_privacy.py`, `hpo_exec.sh`, `remerge_main.sh`, `update_pr.sh`, `delivery_row.sh`) name `tvofi` with the same noreply email; documented in `dev/audit/rca/R12-FRICTION-seat-identity.md`. Carry: dismissed: pending owner ruling on canonical user.name; recorded in `dev/audit/rca/R12-FRICTION-seat-identity.md`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
