# Design: R12-GOV-scan-coverage

- Second note: it answers the review at 7b4c1b1a1d of fbacc1afa0 (section 7 maps each point).
- Read at main 638ef80fdb and base 3ed506859c. Of the files this note edits, two changed between them: `dev/audit/config/class_ratchet.json` and one line of `tools/audit/classes/p2_fact_twice.py`. The writer, selector and live-scope counts were taken again at 638ef80fdb and are equal; the other rows of section 2 were measured at 88b4b39842. Predecessor R12-GOV-ledger-tools: `handoff/gov-ledger-tools` 326e712f4c, read for `tools/audit/fold_ledger.py` (it adds a register writer) and `tests/comment_ratchet.py`; not merged.
- Findings: D11-k3-20 (#4598), D11-k1-5 (#4615), D11-k3-21 (#4632), D11-k3-22 (#4633), D11-k3-24 (#4635), D11-k3-25 (#4636), D11-k3-28 (#4639), D14-k2-1 (#4560), D14-s2-81, D14-s2-06, two judged carries, #3761's owed record.
- No production code, no policy file, no budget. `dev/governance/roles/fixer.md` is a hot file in the roster and needs no edit: its sentence on `tools/audit/seat/tmp_paths.py` becomes true.
- ADR-R12-015 (plan/r12 f35866216b, `ADRS.md`) is named as the approved shape, but its decision covers only the admin-merge instrument. The shape here comes from the roster's brief.

**Rule of the design:** a scanner has one owner for its scope, and it refuses, by name, what it could not read, select or prove.

## 1. Owners and split

One seam, the governance instruments; no concern gets two owners. Two pull requests, so that no pull request is graded by a rule it introduces:

| part | changes | owner of the concern |
|---|---|---|
| p1, the subjects | `tools/audit/seat/tmp_paths.py`, `tools/audit/seat/ref_privacy.py`, `dev/audit/harnesses/mutant_guard.py` with its new `--check`, the harnesses of 2.4, 2.5 and 2.6, the six seat drivers of section 4, four scripts in `tools/audit/classes/`, `dev/audit/config/class_ratchet.json`, `dev/audit/config/bugclasses.json`, one record in `dev/audit/rca/` | each instrument owns its own scope and self-test |
| p2, the graders | two steps in `wave-script` (2.4, 2.10), `tests/harness_headers.py` (header contract), `tools/audit/fold_ledger.py` (register contract), `tools/audit/check_scopes.py`, `.github/workflows/governance.yml` | as named |

`mutant_guard.py` owns the whole guard concern: the guard, the selector, and the rule that both are used. p1 adds the rule and makes the tree pass it; nothing in CI runs it until p2 wires it. `governance.yml`, `fold_ledger.py` and `check_scopes.py` need tvofi's review. The gate and `wave-script` run the head's copy of these graders (they are not in that job's restore list), hence the split by content, not by pinning.

## 2. State and shape

| # | re-measured | shape |
|---|---|---|
| 2.1 #4598 | reproduced: 13 refusals appear once the directory is read | Take prework/r12/4598 f44476768a, without its `PREWORK.md`. `grep(ref, root)` drops its pathspec and `scope()` alone decides. The patch applies at 88b4b39842: 52 checks, 0 failed; `--check` 0 refused, 1.0 s. The step reads the object store, so a harness-only diff already selects it |
| 2.2 #4615 | reproduced: with both refusal exits set to `return 0`, 50 and 168 checks, 0 failed | Each self-test drives `main(["--check", "--ref", <commit>])` in a throwaway repository: rc 1 on a plant, rc 0 on the clean commit, as `tools/audit/seat/bare_array.py` does. Both checks take a root argument for it |
| 2.3 #4632 | reproduced by reading: `_discover()` and `declared_live()` glob only the rounds | Both also read `dev/audit/harnesses/**/*.py` and take a base directory. The marker becomes a line that starts `live-header:`. All 6 marked files have that line; the one harness that has the word in prose, `r10_leaf_solver_closure.py`, does not. The executed set is unchanged today, so no closure moves. The two readers stay separate on purpose (#1148) |
| 2.4 #4635 | reproduced: rc 124 leaves `tests/comment_ratchet.py` modified | p1 arms `mutant_guard` in every in-place writer and adds `mutant_guard.py --check`, defect `guard`. p2 runs it in CI. See 2.14 |
| 2.5 #4636 | reproduced: `0 mutant(s), 0 not as required`, rc 0 | `mutant_guard` gains a selector function (mutants, wanted names) that exits 2 when a wanted name matches nothing. The seven named drivers and the rest of section 4 call it. `--check` has a second defect, `selection`: a module that uses the guard and slices `sys.argv` without calling the selector |
| 2.6 #4633 | reproduced by reading: `check` tests only that the path exists | p1 gives each audit-side detector program an offline `--self-test` that prints `RESULT self_test planted=<n> null=<n>`. p2: `fold_ledger.py check` runs it for every `.py` under `dev/audit/` that a `detector` field cites (60 s each) and refuses `UNCONTROLLED` unless rc is 0, planted is at least 1 and null is 0. A gutted program exits 0 and prints nothing, so it is refused. `dev/audit/harnesses/pulse_replay.py` leaves the `detector` text of `N-silent-stop` in p1 (section 4) |
| 2.7 #4639 | **not reproduced**: the live check exits 0, unclassified 0. The missing CI step stands | See 2.10 |
| 2.8 #4560 | reproduced: 3 | `N-dispatch-overreach` becomes `detector`. For `N-postreview-merge-red` (a census in prose) and `N-stamp-claim-conflict` (one head at a time) the text moves to `detector_idea`. `_status` defines `prototype-only`, which one class uses undefined. p2: `check` refuses `open` with a detector, `detector` without one, `barriered` without a barrier, and an undefined status |
| 2.9 parse carry | reproduced by reading: three scripts skip an unparsable file silently | Delete the `except SyntaxError` and pass the file name to `ast.parse`. The script then exits 1, `ratchet.count` returns none and `tests/class_ratchet.py` fails by name, which is what the other class scripts already do. Each gets a `refuse` row in `class_ratchet.json` (existing mechanism) with a planted bad file. No tracked `.py` is unparsable today |

**2.10 The live scope check.** The class `R11-SELFTEST-LIVE-CAP-RACE` took the committed cap out of the pull-request gate, because two green pull requests could redden main together. A blocking step would reopen it. So `check_scopes.py` gains a switch under which an `over ledger.max_units` line is a `::warning::` and every other refusal still exits 1. One new step in `wave-script`, after its Python setup, runs it with the switch at `--ref HEAD`. That job has no job-level `if:` and `governance.yml` is called on every push to main, light or not, so a merge that touches only `docs/` or `dev/` prints the warning in its own run. `instrument-self-tests` would not: on such a push its `if:` is false (`light` true, `selftests` none).

The step has no `if:`, so it runs on pull requests too. Of the refusals in `check_scopes.py`, `ledger.max_units` is the only one summed over files that separate pull requests can each add to; it warns. Every other refusal is about one file or one configuration line, and it should be red on the pull request that adds it. Today a pull request outside `tools/` and `tests/` gets no scope check at all, so on a push-only step it would redden main instead. Cost: 37 s in a job with a 10 minute limit. `audit-find.js` Prepare stays the refusal for the cap, without the switch. The class's barrier sentence is rewritten in the same pull request.

**2.11 The frontier's CPU grade.** Absolute seconds measure the machine: 96.8 on the CI runner, up to 352.5 elsewhere, for the same `RESULT` values. `headroom_verdict` grades a harness that has a recorded ratio by its CPU over a fixed numpy-and-Python reference run just before and just after it, in the same pinned environment; the limit is 1.5 times the recorded ratio. The other harnesses keep the 60 s rule, and 480 s stays the kill. A spike on one Linux box read 83.4 alone and 79.3, 78.9, 76.2 with three runs at once. **Not measured: another machine.** The 1.5 s reference was too short; use about 8 s. Before recording, the fixer reads the ratio on the CI runner and on one arm64 Mac. Record the **lowest** reading, so the limit is 1.5 times the lowest: the highest reading must pass, and twice the lowest must be refused. If the highest is 1.5 times the lowest or more, report `BLOCKED` with the numbers; do not widen the limit. The header's "< 90 s" goes.

**2.12 Scan notes from #4888.** (a) Without `.git`, `contract_scan` prints one line naming the two refusals it skips. (b) A self-check plants `.git` as a file, as a linked worktree has it. (c) The pin check walks module-level `try`, `if` and `with` bodies in source order and reads `importlib.import_module` with a literal name. The review's prototype reddens one file, `dev/audit/rounds/round10/catchup/arch-s2/probe_scrub_mixin.py`; it is round evidence and joins `LEGACY_CONTRACT_EXEMPT`. A harness outside the rounds is repaired instead.

**2.13 Register text and record.** `N-staleness`: `PYTHONPATH=tests/hastub:custom_components` (with it the script exits 0 with 46 seams; without it, `ModuleNotFoundError`). `N-solve-recompute`: the channel runs on a push to main, in a full gate, and on a pull request that touches `tests/stress.py` or `tests/stress_budgets.json`. #3761: write the class I2 record in `dev/audit/rca/` for its five instances under `dev/governance/roles/root-cause.md`, index it in `_rca`, then close the issue.

**2.14 The guard rule, `mutant_guard.py --check`.** Corpus: every tracked `.py` under `dev/audit/harnesses` and `tools/audit/seat`, the two places from which drivers are run again. It is not a defect in `tests/harness_headers.py`, for three reasons: `_contract_paths` there also reads the rounds; `_CONTRACT_PREFILTER` returns before the scan for 5 of the 20 harness writers; and that script's measured reads hold no `tools/audit/seat` file, so a seat driver would be graded only by accident or at the price of running the frontier harness for every seat change.

- `guard`: a `finally` that writes a file, directly or through a function of the same module (one call deep), in a module that does not **import** `mutant_guard` and **call** `arm` or `guarded`. A write is `write_text`, `write_bytes`, `open` in a write mode, `shutil.copy*`, `shutil.move`, `os.replace`, or a git `checkout` or `restore`. A comment that names the guard does not count.
- `selection`: as 2.5, with the same import-and-call test.
- It exits 1 on a defect, on a file it cannot parse, on an empty corpus and on a stale exemption. Exemptions are a table in the module: path, defect, reason. It starts with the temporary-copy writers and `mutant_run.py` of section 4, nothing else.
- **Rounds are out of the corpus.** They hold 40 such modules (23 when only the first three kinds of write are counted). They are the evidence of a round, run by its seats, and `dev/audit/README.md` already sends an on-disk edit there to a worktree of its own. Rewriting them would change what a verdict cites; exempting them would add 40 entries that protect nothing.
- p2's step runs `--check` in `wave-script`, because a pull request that touches only harnesses does not run `instrument-self-tests`.

```
before: scope() names a directory -> hand-kept pathspec omits it -> 0 refused
after:  scope() -> the only filter -> refusal -> exit code pinned by the self-test
        driver -> mutant_guard --check (harnesses, seat) -> wave-script, every run
        register -> fold_ledger check -> detector --self-test -> planted/null -> UNCONTROLLED
```

**Invariants kept:** the set of executed harnesses; every class count in `class_ratchet.json`; wave records stay out of the temp-path scan; round evidence stays out of the guard rule; `mutant_guard.arm` and `guarded` keep their signatures; `LEGACY_CONTRACT_EXEMPT` only shrinks, except as 2.12(c) allows.

## 3. Alternatives rejected

- **Add the directory to the pathspec (2.1):** two lists stay, and the next `scope()` edit repeats the defect.
- **Execute every harness (2.3):** 30 of 145 frozen headers were red on round 4 alone (comment in `_discover`).
- **Run each recorded detector instead of its self-test (2.6):** they need the network or a cache, and a zero count does not tell a clean tree from a dead program.
- **A positive-control text field in the register (2.6):** nothing runs a text field.
- **`guard` and `selection` as harness-contract defects (the first note):** wrong corpus on both sides, see 2.14.
- **A self-test for `pulse_replay.py` (2.6):** it would prove a program that detects nothing on its own; `tools/audit/seat/pulse.py` judges, and CI already runs its self-test.
- **The live scope step on pushes only (2.10):** a file no scope covers would be seen first on main.
- **Skip an unparsable file with a warning (2.9):** the count still falls, and the ratchet passes a fall.
- **Raise the 480 s bound (2.11):** on the CI runner a doubled harness (about 194 s) already passes at 240.
- **Count calls instead of CPU (2.11):** it misses work added inside `SystemIdentification.step`, which is the cost being guarded.

## 4. Sibling sites

- **`guard`, the command:** the rule of 2.14 over every tracked `.py` at both SHAs: `dev/audit/harnesses` 20, `tools/audit/seat` 6, rounds 40, elsewhere 6.
  - **Harnesses, 20;** the issue names 8. The other 12: `boost_tail_mutants.py`, `learner_freeze_mutants.py`, `owner_only_mutants.py`, `r10_anchor_vacuous.py`, `r10_ci_gate_core.py`, `r10_ci_layout_u4/mutants.py`, `r10_dhw_start_hysteresis_mutants.py`, `r10_mutant_skip/null_drive.py`, `r10_replay_real_day_mutants.py`, `r11_owner_cooling_autoreturn_mutants.py`, `r11_owner_fault_hold_mutants.py`, `start_counter_edges_mutants.py`. One that writes a tracked file is armed; one that writes only a temporary copy is exempted with its reason.
  - **Seat drivers, 6, all armed in p1:** `r10_deeplink_mutants.py`, `r10_ledger_mutants.py`, `r10_mandate_guard_mutants.py`, `r10_roster_ops_mutants.py`, `r10_roster_sync_mutants.py`, `r10_stamp_round_mutants.py`. All rewrite tracked files. Only the mandate driver handles SIGTERM; its handler goes, since the guard's replaces it. Arm around the run, never at import, so that each `--self-test` still works in a modified tree. The import uses the path insertion of `tools/audit/seat/mutant_run.py`, whose in-place mode is already armed.
  - **Elsewhere, 6, out:** `tests/case_select.py`, `tests/entities.py`, `tests/mutation_table.py` and `tools/audit/product_reads.py` write only to temporary trees. `dev/audit/waves/w5-g5-195-coverage/mutation_probe.py` and `dev/archive/handoff/r9-f2-solver-4/mutation_proof.py` write tracked files and are finished wave records, out for the reason the rounds are.
  - Shell harnesses, which a Python scan cannot read, and writers with no `finally` are out; the body names them.
- **`selection`:** 15 harnesses use the guard and slice `sys.argv`; the issue names 7, one of which (`r10_train_overlap_grade_p4_mutants.py`) is not guarded yet. Read the rest one by one: some exit non-zero already and only need the shared call, and `r10_carry_parser_mutants.py` ignores its selector. The six seat drivers join once armed: four exit 2 on an unknown name today and two end in a `KeyError`; all call the selector. `mutant_run.py` hands the slice to `argparse` and takes no mutant name: exempt, with that reason.
- **Detectors:** `path_tokens` over every `detector` field finds five programs under `dev/audit/`. Four get the self-test: `r10_rca_flush_dispatch.py`, `r10_rca_sav_estimate.py`, `livehead_cancels.py` and `dev/audit/rca/relay_handoff_lag.py`. In `r10_rca_flush_dispatch.py` it replaces `get()`. In `r10_rca_sav_estimate.py` numeric imports move into the arms, so it runs under `python3 -I`. The others need the `RESULT` line and the spelling `--self-test` where they lack it. The fifth, `pulse_replay.py`, is a replay that needs `gh`: the field keeps `tools/audit/seat/pulse.py`, which is the detector, and the replay sentence moves word for word to `non_round_note`. Detectors under `tests/` and `tools/` are out: they are gate scripts, class counters with planted rows in `class_ratchet.json`, or seat tools, and the finding is about programs that nothing runs.
- **Parse skips:** `n_finally_return.py` has the same silent skip and is fixed too. `n_instrument_locator.py` skips undecodable files, and `blob_units` in `check_scopes.py` reads one as empty: both refuse by name for a text suffix (no tracked text file is undecodable today, 21855 read). `pkg_types.py` and `n_stale_step_actuation.py` catch the error on an expression string, not a file: out.
- **Self-tests nothing runs:** `mutant_guard.py --self-test` has no CI step. It joins `self-tests-outside-seat`, unless R12-GOV-selftest-seat has wired it first (section 6).
- D12 setups: none; no configuration key or entity is touched.

## 5. Evidence, by file

Each row fails first on today's code. The finders' harnesses are on `r12pre/find/D11-k1`, `-k3` and `r12pre/find/D14-k2`; run them at both ends.

| file | failing check first | null control | mutation target |
|---|---|---|---|
| `tmp_paths.py` | plant under each `scope()` root, rc 1 | a wave record is not refused | restore the pathspec; `return 0` |
| `ref_privacy.py` | planted commit, rc 1 | clean commit, rc 0 | `return 0` in `check` |
| `mutant_guard.py` selector | unknown name, rc 2 | known name selects one; no name selects all | drop the empty test |
| `mutant_guard.py --check` | planted repository, rc 1 for each: an unguarded writer under `dev/audit/harnesses`; one under `tools/audit/seat`; one with no numeric or timing word; one that restores through a helper; one that names the guard only in a comment; an unselected driver; an unparsable file; a stale exemption; no file | the same unguarded writer under `dev/audit/rounds/round9` is not refused; a guarded writer passes; an exempted temporary-copy writer passes | each corpus root, each defect, the call test, the helper step, each refusal |
| class scripts | planted unparsable file is refused | the same file made parsable: every count as recorded | restore each `except` |
| `harness_headers.py` | planted base: a marked harness is discovered; a pin after a `try:` import is refused; a doubled frontier ratio is refused | the prose mention is not discovered; main's ratio passes; the highest recorded reading passes | the glob, the marker, each defect, the limit |
| `fold_ledger.py` | stub detector gutted: `UNCONTROLLED`; each status rule planted | a working stub and the committed register: 0 violations | each new refusal |
| `check_scopes.py` | an uncovered path exits 1 with the switch on | an over-cap seat warns, rc 0; without the switch, rc 1; the live scopes at main, rc 0 | the switch's branch |

On the real tree, `--check` lists the 26 writers at p1's parent (minus those exempted as temporary) and nothing at p1's head: report both counts in p1. p2's `fold_ledger.py check` gives 0 `UNCONTROLLED` on the register as p1 leaves it, and names `pulse_replay.py` on the register before p1.

After p2 merges, the first push to main that touches only `docs/` or `dev/` must show the live scope step in its `wave-script` run: name that run in #4639.

For #4635 also run `timeout 20` on each armed harness and seat driver and require a clean `git status`. Doubling the frontier for real is `NDRAW` 16 to 32, once, by hand; the self-check uses planted figures. No golden fixture moves, so neither claim file is touched.

## 6. Serial position, closures, carries

- **Order:** R12-GOV-ledger-tools merges, then p1, then p2. `governance.yml`: the plan puts this group before R12-GOV-selftest-policy, which is already in progress; p2 rebases over it. `r10_rca_flush_dispatch.py` is shared with R12-GOV-metrics (D14-s1-83): the second to merge re-measures.
- **R12-GOV-selftest-seat, order not settled here:** its design (2ebfb4aea1) puts itself first and the first version of this one did the same; the roster has no edge between them. The orchestrator rules (below). The design works in either order. The second group to merge drops the `mutant_guard.py --self-test` wiring, rebases `fold_ledger.py`, and rebases `r10_roster_sync_mutants.py` and `r10_deeplink_mutants.py`, where that group repairs stale plants and this one arms the run.
- **Revalidate** when ledger-tools merges: this note relies on `path_tokens` and `check` in `fold_ledger.py` keeping their shape.
- **Closures:** `tools/ci/selftest_closures.json` is re-recorded on Linux in p1 (the drivers' self-test steps now read `mutant_guard.py`) and in p2 (`self-tests-outside-seat` changes its `run:` text). The two new steps sit in `wave-script`, which `wiring_gaps` does not read, so they need no scope output. R12-GOV-metrics also adds steps to `governance.yml` and entries to that file: the second to merge re-records. A new harness goes through `ci_predict.py --apply-inert`.
- **Text rule:** the findings listed in the roster's carry stay with their text groups; p1 and p2 name any whose sentence they change.
- **Issues:** p1 closes #4598, #4615 and #3761. p2 closes #4632, #4633, #4635, #4636, #4639 and #4560. #4639's body gives the not-reproduced reading and the new step.
- **decision: orchestrator:** which of this group and R12-GOV-selftest-seat merges first. No fixer starts before the ruling is quoted on the verdict. For the record: ADR-R12-015 does not describe this group (see the top).

## 7. Answers to the review at 7b4c1b1a1d

| point | answer |
|---|---|
| 1, corpus of `guard` | rounds out, with the reason and a null control: 2.14, section 5. Class closed by a count over every tracked `.py`: section 4 |
| 2, fifth detector | `pulse_replay.py` cited outside the `detector` field: 2.6, section 4 |
| 3, six seat drivers | armed in p1, and the rule reaches their directory: 2.14, section 4 |
| 4, live scope step | in `wave-script`, every run: 2.10 |
| serial order | open, routed: section 6 |
| notes for the fixer | prefilter and import-and-call: 2.14. Frontier reading: 2.11. Pin exemption: 2.12(c). Undecodable file: section 4. R12-GOV-metrics: section 6 |
