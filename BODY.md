Closes the orphan `survivors.txt` consumer gap recorded in `R11-RCA-CLASS-I1` (`B3.5`) without automating survivor triage (`ci-autofix.md`).

- Adds `tools/audit/seat/mutant_router.py` (reusing `tests/mutation_table.py`'s `survivor_sites`, `anchor_sites`, `candidates`, `LISTED` and `tools/audit/seat/survivor_list.py`'s `TRIAGED`): parses `survivors.txt`, `mutation_table.py` text/JSON (`survived.json`, `tests/mutation_survivors.json`), and `mutant_run.py --diff`; excludes triaged equivalents by file, line and operator, `killed_by` pins (unless the input says `PIN NOT REPRODUCED`), and records of a site the checkout no longer draws; counts the sites a run left unjudged as `unmeasured`; deduplicates txt+JSON twins; optionally filters with `--changed-files FILE`; ranks guards and branches before boundaries/clamps, control-flow deletions, and constants (`GUARD_OFF` > `EXCEPT_OFF` > `WHILE_OFF` > `BOOLOP` > `CMP_BOUND` > `CLAMP_DROP` > `RAISE_DEL` > `RETURN_DEL` > `CALL_DEL` > `CONST`); emits compact Markdown (`--format md`) or JSON (`--format json`) briefs capped at `--top` (default 5) per owning module; and fails closed (exit 2) on malformed lines or JSON shapes, on a spec-mode `SURVIVED <name>` (it names no site) and on a run that reached no verdict, unless `--warn-malformed` is passed.
- `tools/audit/seat/survivor_list.py`: a `[triaged equivalent]` mark takes off its own operator, not its whole line. The router imports that grammar, and the check itself dropped a line's other survivor the same way.
- Adds companion doc `tools/audit/seat/instruments/mutant_router.py.md` and registers it in `tools/audit/seat/INSTRUMENTS.md`.
- Adds the minimal `mutant-router` step to `.github/workflows/governance.yml` under `instrument-self-tests` (matching the existing `survivor-list` step). This workflow edit is required by `tools/audit/seat/selftest_wiring.py --check` (`SELF_TEST_RE`) so `ci_predict.py` and `body_push.sh` pass, and requires owner review at merge.
- Applies the two `INERT READS` entries predicted by `tools/pr/ci_predict.py --apply-inert` in `tests/closures.json` (`tests/class_ratchet.py`, `tests/entities.py`).

## Head

`4447227aa1b6d04322a887eb090bff9324a87e59`

This round answers the block at `c8d0f60023de853937b3fe07c6da70c29bc6edd6` with four commits on top of it: failing tests, the repair, the `--repo-root` repair, and the dropped branches. Merge base `7aaeca63f4714c93fc586e68efb0b3bde8ec762a`; `git merge-tree --write-tree origin/main HEAD` exits 0 against `e24da1b7f0dc23ab69cd691a218c8cb5ba7afaea`, so main is not merged in.

## Mutation proof

`mutant_run.py --probe --diff c8d0f60023de853937b3fe07c6da70c29bc6edd6...HEAD --mutant '<file>:<line> LINE_REVERT' --cmd 'python3 -I tools/audit/seat/<script>.py --self-test'`:

- PROOF tools/audit/seat/survivor_list.py:48 LINE_REVERT: killed by tools/audit/seat/mutant_router.py, which the diff changed; green on the head and on an inert edit
- PROOF tools/audit/seat/survivor_list.py:48 LINE_REVERT: killed by tools/audit/seat/survivor_list.py, which the diff changed; green on the head and on an inert edit
- PROOF tools/audit/seat/mutant_router.py:475 LINE_REVERT: killed by tools/audit/seat/mutant_router.py, which the diff changed; green on the head and on an inert edit
- PROOF tools/audit/seat/mutant_router.py:387 LINE_REVERT: killed by tools/audit/seat/mutant_router.py, which the diff changed; green on the head and on an inert edit

One hand mutant per finding, on a copy of the head, each driven with `mutant_router.py --self-test`:

- finding 1, the triaged set compared without its operator: rc 1, `FAIL a triaged CMP_BOUND leaves GUARD_OFF on the same line active`.
- finding 2, `MUTATION TABLE PASSED` taken out of the accepted lines: rc 1, 3 failed, among them the captured CI stdout and the census of every printed line.
- finding 3, the mutated line stored as the source line: rc 1, 7 failed, first `--diff rows show the source line`.
- finding 4, a table operator without a site kept: rc 1, `FAIL stale: a table operator`.
- `--repo-root`, the sites named from that root again: rc 1, 7 failed.

Failing tests first: the new self-test over the code of `c8d0f600` is the first commit of this round, 33 checks, 11 failed, its null controls green.

## Null control

- The unedited copy the hand mutants start from: rc 0, 50 checks, 0 failed.
- Two untriaged operators on one line are both active; a `gap` triage excludes nothing; `--no-stale-check` keeps the stale row; `--top 1` is accepted and cuts to one; an operator no producer here draws is kept, since it cannot be judged stale. All in the self-test.
- The census of printed lines requires each listed no-verdict line to be found and refused, so an accept-everything pattern fails it.
- Empty input and a log of kills and triaged equivalents emit 0 briefs, exit 0. An empty `--changed-files` list filters out all 10 rows.

## Figures

Reviewer's harness `producer_probe.py` (`probe/rev-4848-2358b4b2`, `ev/`), one line changed: its fixture names sites with `m.candidates(m.ROOT/mod, ...)` instead of `repo/mod`, because a ledger anchor is relative to the repository and the unmodified fixture writes an absolute path into it. Unmodified, both P4 arms at this head read 1 active for that reason; every other arm is the same either way.

| arm | `c8d0f600` | this head |
|---|---|---|
| P1, only CMP_BOUND triaged | 0 active | 1 active, `GUARD_OFF` |
| P2, the table's own stdout | rc 2 | rc 0, 1 active |
| P2, `SKIP` row | rc 2 | rc 0, `unmeasured` 1 |
| P3, `GUARD_OFF` on a line without one | 1 active | 0 active, `stale` 1 |
| P4, ledger-equivalent as `--diff` prints it | 1 active, source shown as `if False:` | 0 active, `equivalent` 1 |
| P5, `FORKCAP`, `HAND-OWED`, spec name | rc 2, 3 lines | rc 2, 1 line: `SURVIVED ret_hi` |
| `ev/real_table_stdout.txt` | rc 2 | rc 0, 0 briefs |

- Found while testing the repair: `mutant_router.py tests/mutation_survivors.json --repo-root <another checkout>` showed 0/0 with `stale=457`; now 148/457 over 40 modules, as without the flag.
- `python3 -I tools/audit/seat/mutant_router.py --self-test` -> `mutant_router self-test: 50 checks, 0 failed`
- `python3 -I tools/audit/seat/survivor_list.py --self-test` -> `survivor_list self-test: 21 checks, 0 failed`
- `python3 -I tools/audit/seat/selftest_wiring.py --check` -> `175 self-testing, 175 wired, 0 unwired`, `0 index gap(s)`
- `python3 tools/ci/selftest_scope.py --self-test` -> `185 checks, 0 failed`; `record --step mutant-router --step survivor-list` re-run at the head leaves the file unchanged
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `0 refused, 0 stale allow entries`
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `python3 tools/pr/ci_predict.py --base origin/main` -> no closures, fast, governance or instrument red predicted
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` -> `MODE: FULL`, because `tools/ci/selftest_closures.json` changed; the body's earlier SCOPED figure was wrong. Of that full set this seat ran `tests/doc_claims.py` (`ALL 476 checks PASSED`), `tests/harness_headers.py` (see `## Red checks`) and `tests/entities.py` (`ALL 3254 ENTITY CHECKS PASSED`); the rest is CI's.
- Producer lines, by rule: every `print` whose text is literal in `mutation_table.py`'s `main` (from the scope header on), `sampled_pool` and `budget_refusal`, and in `mutant_run.py`'s `run_diff`, plus the output of `pin_results`, `pin_reverification`, `budget_refusal` and `partial_note` called directly. Each is read, or is one of eight listed no-verdict or site-less forms and refused. `baseline_refusal` and `null_control_refusal` print no-verdict runs, refused by the same rule.

## Unpinned sites

Every mutant `mutant_run.py` draws on the lines of `mutant_router.py` above its self-test helpers was driven: 252 driven, 15 survived, all `CONST_SWAP`.

- Lines 40, 42: the index in `sys.path.insert`. Both directories are found at 0 or 1.
- Lines 53, 55, 56, 57, 59 to 64, 67: a risk weight one higher. The self-test pins the order of all operators, and the weights mean nothing else.
- Line 330: `r.line or 1`, a tie-break for a record without a line; no file line is 0.
- Line 493: JSON indentation.

In `survivor_list.py`, `mutant_run.py --diff <merge base>...HEAD` draws 11: the LINE_REVERT of survivor_list.py:44, survivor_list.py:45, survivor_list.py:46, survivor_list.py:48, survivor_list.py:68 and survivor_list.py:70 are all killed, and the one survivor is line 145, the new self-test check itself deleted.

## Red checks

- `governance / instrument-self-tests`, step "Show the self-test scope refusing its own fixtures": `STALE tools/ci/selftest_closures.json: its steps differ from the workflow's: missing ['mutant-router'], extra []`. Cause: the `mutant-router` step was added to `.github/workflows/governance.yml` without its entry in `tools/ci/selftest_closures.json`. Repaired by `python3 tools/ci/selftest_scope.py record --step mutant-router` on Linux with `strace` (recorded 1 step, 0 failed, 0 broken trace), committed as `a9b8ce73`, which changes only that file (+23 lines). Cheaper detector, run locally before this handoff: `python3 -I tools/audit/seat/mutant_router.py --self-test` -> `mutant_router self-test: 15 checks, 0 failed` (rc=0; the step's own grep for `^mutant_router self-test: [1-9][0-9]* checks, 0 failed$` matches); `python3 tools/ci/selftest_scope.py --self-test` -> `185 checks, 0 failed` (rc=0), now with the `mutant-router` entry in place. The `_fold_worker` tracebacks in the red log are the mutant run refusing its mutants, not failures, as the brief says.
- `gate` (job `158378333741`, at `c8d0f60023de853937b3fe07c6da70c29bc6edd6`): an edit run's gate ran while this head's code run `51235960795` was still unfinished and printed "at this head are still being judged; their gate decides". That code run then concluded success. No defect in this diff; no cheaper detector, since it is the order of two runs.

- `ciproxy/4848-c8d0f600` read FAIL on one `stress.py` timing check (69.49x against a 68.54x budget) and on `owner-only-launcher` under load; the reviewer holds neither to be in this diff's reach. No cheaper detector: both measure the machine.
- `tests/harness_headers.py` on this seat: 111 of 112 passed. The one failure is `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py`, `cpu=258.1s against 240s`, with other suites running beside it. The file is not in this diff, and it failed the same way in the earlier round (286.3s).

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
