# Design: R12-GOV-scan-coverage

- Read at main 88b4b39842 and base 3ed506859c; every tool file below is identical at both (`scopes.json`, one line of `p2_fact_twice.py` and ten harnesses moved). Predecessor R12-GOV-ledger-tools: `handoff/gov-ledger-tools` 326e712f4c, read for `tools/audit/fold_ledger.py` (it adds a register writer) and `tests/comment_ratchet.py`; not merged.
- Findings: D11-k3-20 (#4598), D11-k1-5 (#4615), D11-k3-21 (#4632), D11-k3-22 (#4633), D11-k3-24 (#4635), D11-k3-25 (#4636), D11-k3-28 (#4639), D14-k2-1 (#4560), D14-s2-81, D14-s2-06, two judged carries, #3761's owed record.
- No production code, no policy file, no budget. `dev/governance/roles/fixer.md` is a hot file in the roster and needs no edit: its sentence on `tools/audit/seat/tmp_paths.py` becomes true.
- ADR-R12-015 (plan/r12 f35866216b, `ADRS.md`) is named as the approved shape, but its decision covers only the admin-merge instrument. The shape here comes from the roster's brief.

**Rule of the design:** a scanner has one owner for its scope, and it refuses, by name, what it could not read, select or prove.

## 1. Owners and split

One seam, the governance instruments; no concern gets two owners. Two pull requests, so that no pull request is graded by a rule it introduces:

| part | changes | owner of the concern |
|---|---|---|
| p1, the subjects | `tools/audit/seat/tmp_paths.py`, `tools/audit/seat/ref_privacy.py`, `dev/audit/harnesses/mutant_guard.py` and the harnesses of 2.4, 2.5 and 2.6, four scripts in `tools/audit/classes/`, `dev/audit/config/class_ratchet.json`, `dev/audit/config/bugclasses.json`, one record in `dev/audit/rca/` | each instrument owns its own scope and self-test |
| p2, the graders | `tests/harness_headers.py` (harness contract), `tools/audit/fold_ledger.py` (register contract), `tools/audit/check_scopes.py`, `.github/workflows/governance.yml` | as named |

`governance.yml`, `fold_ledger.py` and `check_scopes.py` need tvofi's review. The gate and the `wave-script` job both run the head's copy of p2's graders (they are not in that job's restore list), hence the split by content, not by pinning.

## 2. State at 88b4b39842 and shape

| # | re-measured | shape |
|---|---|---|
| 2.1 #4598 | reproduced: 13 refusals appear once the directory is read | Take prework/r12/4598 f44476768a, without its `PREWORK.md`. `grep(ref, root)` drops its pathspec and `scope()` alone decides. The patch applies at 88b4b39842: 52 checks, 0 failed; `--check` 0 refused, 1.0 s. The step reads the object store, so a harness-only diff already selects it |
| 2.2 #4615 | reproduced: with both refusal exits set to `return 0`, 50 and 168 checks, 0 failed | Each self-test drives `main(["--check", "--ref", <commit>])` in a throwaway repository: rc 1 on a plant, rc 0 on the clean commit, as `tools/audit/seat/bare_array.py` does. Both checks take a root argument for it |
| 2.3 #4632 | reproduced by reading: `_discover()` and `declared_live()` glob only the rounds | Both also read `dev/audit/harnesses/**/*.py` and take a base directory. The marker becomes a line that starts `live-header:`. All 6 marked files have that line; the one harness that has the word in prose, `r10_leaf_solver_closure.py`, does not. The executed set is unchanged today, so no closure moves. The two readers stay separate on purpose (#1148) |
| 2.4 #4635 | reproduced: rc 124 leaves `tests/comment_ratchet.py` modified | p1 arms `mutant_guard` in every in-place writer. p2 adds the contract defect `guard`: a `finally` that writes a file or runs a git restore, in a module that does not use `mutant_guard` |
| 2.5 #4636 | reproduced: `0 mutant(s), 0 not as required`, rc 0 | `mutant_guard` gains a selector function (mutants, wanted names) that exits 2 when a wanted name matches nothing. The seven named drivers call it. p2 adds the defect `selection`: a module that uses the guard and slices `sys.argv` without calling it |
| 2.6 #4633 | reproduced by reading: `check` tests only that the path exists | p1 gives each audit-side detector program an offline `--self-test` that prints `RESULT self_test planted=<n> null=<n>`. p2: `fold_ledger.py check` runs it for every `.py` under `dev/audit/` that a `detector` field cites (60 s each) and refuses `UNCONTROLLED` unless rc is 0, planted is at least 1 and null is 0. A gutted program exits 0 and prints nothing, so it is refused |
| 2.7 #4639 | **not reproduced**: the live check exits 0, unclassified 0. The missing CI step stands | See 2.10 |
| 2.8 #4560 | reproduced: 3 | `N-dispatch-overreach` becomes `detector`. For `N-postreview-merge-red` (a census in prose) and `N-stamp-claim-conflict` (one head at a time) the text moves to `detector_idea`. `_status` defines `prototype-only`, which one class uses undefined. p2: `check` refuses `open` with a detector, `detector` without one, `barriered` without a barrier, and an undefined status |
| 2.9 parse carry | reproduced by reading: three scripts skip an unparsable file silently | Delete the `except SyntaxError` and pass the file name to `ast.parse`. The script then exits 1, `ratchet.count` returns none and `tests/class_ratchet.py` fails by name, which is what the other class scripts already do. Each gets a `refuse` row in `class_ratchet.json` (existing mechanism) with a planted bad file. No tracked `.py` is unparsable today |

**2.10 The live scope check.** The class `R11-SELFTEST-LIVE-CAP-RACE` took the committed cap out of the pull-request gate, because two green pull requests could redden main together. A blocking step would reopen it. So `check_scopes.py` gains a switch under which an `over ledger.max_units` line is a `::warning::` and every other refusal still exits 1. One new step in `instrument-self-tests` runs it on a push to main only. `audit-find.js` Prepare stays the refusal for the cap, without the switch. The class's barrier sentence is rewritten in the same pull request.

**2.11 The frontier's CPU grade.** Absolute seconds measure the machine: 96.8 on the CI runner, up to 352.5 elsewhere, for the same `RESULT` values. `headroom_verdict` grades a harness that has a recorded ratio by its CPU over a fixed numpy-and-Python reference run just before and just after it, in the same pinned environment; the limit is 1.5 times the recorded ratio. The other harnesses keep the 60 s rule, and 480 s stays the kill. A spike on one Linux box read 83.4 alone and 79.3, 78.9, 76.2 with three runs at once. **Not measured: another machine.** The 1.5 s reference was too short; use about 8 s. Before recording, the fixer reads the ratio on the CI runner and on one arm64 Mac. If the highest is 1.5 times the lowest or more, report `BLOCKED` with the numbers; do not widen the limit. The header's "< 90 s" goes.

**2.12 Scan notes from #4888.** (a) Without `.git`, `contract_scan` prints one line naming the two refusals it skips. (b) A self-check plants `.git` as a file, as a linked worktree has it. (c) The pin check walks module-level `try`, `if` and `with` bodies in source order and reads `importlib.import_module` with a literal name. Harnesses this newly reddens are repaired; only frozen round evidence may join `LEGACY_CONTRACT_EXEMPT`.

**2.13 Register text and record.** `N-staleness`: `PYTHONPATH=tests/hastub:custom_components` (with it the script exits 0 with 46 seams; without it, `ModuleNotFoundError`). `N-solve-recompute`: the channel runs on a push to main, in a full gate, and on a pull request that touches `tests/stress.py` or `tests/stress_budgets.json`. #3761: write the class I2 record in `dev/audit/rca/` for its five instances under `dev/governance/roles/root-cause.md`, index it in `_rca`, then close the issue.

```
before: scope() names a directory -> hand-kept pathspec omits it -> 0 refused
after:  scope() -> the only filter -> refusal -> exit code pinned by the self-test
        register -> fold_ledger check -> detector --self-test -> planted/null -> UNCONTROLLED
```

**Invariants kept:** the set of executed harnesses; every class count in `class_ratchet.json`; wave records stay out of the temp-path scan; `mutant_guard.arm` and `guarded` keep their signatures; exemption tables only shrink, except as 2.12(c) and section 4 allow.

## 3. Alternatives rejected

- **Add the directory to the pathspec (2.1):** two lists stay, and the next `scope()` edit repeats the defect.
- **Execute every harness (2.3):** 30 of 145 frozen headers were red on round 4 alone (comment in `_discover`).
- **Run each recorded detector instead of its self-test (2.6):** they need the network or a cache, and a zero count does not tell a clean tree from a dead program.
- **A positive-control text field in the register (2.6):** nothing runs a text field.
- **Skip an unparsable file with a warning (2.9):** the count still falls, and the ratchet passes a fall.
- **Raise the 480 s bound (2.11):** on the CI runner a doubled harness (about 194 s) already passes at 240.
- **Count calls instead of CPU (2.11):** it misses work added inside `SystemIdentification.step`, which is the cost being guarded.

## 4. Sibling sites

- **`guard`:** an AST scan of `dev/audit/harnesses` for a `finally` that writes finds 20 unguarded modules; the issue names 8. The other 12: `boost_tail_mutants.py`, `learner_freeze_mutants.py`, `owner_only_mutants.py`, `r10_anchor_vacuous.py`, `r10_ci_gate_core.py`, `r10_ci_layout_u4/mutants.py`, `r10_dhw_start_hysteresis_mutants.py`, `r10_mutant_skip/null_drive.py`, `r10_replay_real_day_mutants.py`, `r11_owner_cooling_autoreturn_mutants.py`, `r11_owner_fault_hold_mutants.py`, `start_counter_edges_mutants.py`. One that writes a tracked file is armed; one that writes only a temporary copy gets a `guard` exemption with its reason beside it. Out of scope: shell harnesses, which the Python scan cannot read (name them in the body), and writers with no `finally`.
- **`selection`:** 15 modules use the guard and slice `sys.argv`; the issue names 7, one of which (`r10_train_overlap_grade_p4_mutants.py`) is not guarded yet. Read the rest one by one: some exit non-zero already and only need the shared call, and `r10_carry_parser_mutants.py` ignores its selector.
- **Detectors:** four programs qualify: `r10_rca_flush_dispatch.py`, `r10_rca_sav_estimate.py`, `livehead_cancels.py` and `dev/audit/rca/relay_handoff_lag.py`. The last two have a passing self-test and need the `RESULT` line, and `livehead_cancels.py` also the spelling `--self-test`. In `r10_rca_flush_dispatch.py` the self-test replaces `get()`. In `r10_rca_sav_estimate.py` numeric imports move into the arms, so the self-test runs under `python3 -I`.
- **Parse skips:** `n_finally_return.py` has the same silent skip and is fixed too. `n_instrument_locator.py` skips undecodable files: refuse for a text suffix. `pkg_types.py` and `n_stale_step_actuation.py` catch the error on an expression string, not a file: out.
- **Self-tests nothing runs:** `mutant_guard.py --self-test` has no CI step. It joins `self-tests-outside-seat`.
- D12 setups: none; no configuration key or entity is touched.

## 5. Evidence, by file

Each row fails first on today's code. The finders' harnesses are on `r12pre/find/D11-k1`, `-k3` and `r12pre/find/D14-k2`; run them at both ends.

| file | failing check first | null control | mutation target |
|---|---|---|---|
| `tmp_paths.py` | plant under each `scope()` root, rc 1 | a wave record is not refused | restore the pathspec; `return 0` |
| `ref_privacy.py` | planted commit, rc 1 | clean commit, rc 0 | `return 0` in `check` |
| `mutant_guard.py` | unknown name, rc 2 | known name selects one; no name selects all | drop the empty test |
| class scripts | planted unparsable file is refused | the same file made parsable: every count as recorded | restore each `except` |
| `harness_headers.py` | planted base: a marked harness is discovered; an unguarded writer, an unselected driver and a pin after a `try:` import are refused; a doubled frontier ratio is refused | the prose mention is not discovered; a guarded writer passes; main's ratio passes | the glob, the marker, each defect, the limit |
| `fold_ledger.py` | stub detector gutted: `UNCONTROLLED`; each status rule planted | a working stub and the committed register: 0 violations | each new refusal |
| `check_scopes.py` | an uncovered path exits 1 with the switch on | an over-cap seat warns, rc 0; without the switch, rc 1 | the switch's branch |

On the real corpus, p2's two harness defects list p1's subjects at p1's parent and nothing at p1's head: report both counts.

For #4635 also run `timeout 20` on each armed harness and require a clean `git status`. Doubling the frontier for real is `NDRAW` 16 to 32, once, by hand; the self-check uses planted figures. No golden fixture moves, so neither claim file is touched.

## 6. Serial position, closures, carries

- **Order:** R12-GOV-ledger-tools merges, then p1, then p2. `fold_ledger.py`: before R12-GOV-selftest-seat. `governance.yml`: the plan puts this group before R12-GOV-selftest-policy, which is already in progress; p2 rebases over it. `r10_rca_flush_dispatch.py` is shared with R12-GOV-metrics (D14-s1-83): the second to merge re-measures.
- **Revalidate** when ledger-tools merges: this note relies on `path_tokens` and `check` in `fold_ledger.py` keeping their shape.
- **Closures:** p2 changes a step's `run:` text and adds a step, so `tools/ci/selftest_closures.json` is re-recorded for both on Linux. The new step needs an id and an `if:` that reads its own scope output, or `wiring_gaps` refuses it. A new harness goes through `ci_predict.py --apply-inert`.
- **Text rule:** the findings listed in the roster's carry stay with their text groups; p1 and p2 name any whose sentence they change.
- **Issues:** p1 closes #4598, #4615 and #3761. p2 closes #4632, #4633, #4635, #4636, #4639 and #4560. #4639's body gives the not-reproduced reading and the new step.
- **Open for the orchestrator:** none that blocks. For the record: ADR-R12-015 does not describe this group (see the top).
