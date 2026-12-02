R11-INSTR-mutation-proof: the mutation proof a fixer owes and a reviewer checks (`dev/audit/rca/R11-RCA-MUTATION-VACUOUS.md` is the design).

- `tools/audit/seat/mutant_run.py` diff mode gains LINE_REVERT: each 1:1-modified line restored to its base text, so the fix itself is a candidate mutant. A revert whose base text names a `module.attr` the head module no longer defines is printed `HAND-OWED` and never run, because it would die of a missing name, a kill any test makes. The changed lines are ordered first (every LINE_REVERT, then the other operators on modified lines, then pure additions), and `--max-mutants` caps after that order.
- `--probe` is the vacuity probe, run by the fixer before the handoff and by the reviewer at the head. It prints `PROOF`, `SURVIVED` or `VACUOUS <name> rule A|B: <why>`, never a bare red. Rule A refuses a kill by a check that names no file the diff added or changed. Rule B refuses a check that is red on the unmutated head, or red on an inert edit (a comment line appended) of the mutant's file, i.e. one that kills any change. Rule C (the mutant edits no added line) prints an `ADVISORY` and never moves rc.
- Carry 1, the mutation run that times out or is not a measurement, is answered by this bullet and the next two. The per-mutant timeout is measured: 3 x the slower of the killing script's `tests/closures.json` seconds and this host's own unedited run, at least 60 s; `--timeout` or `MUTANT_RUN_TIMEOUT_S` still overrides it. A baseline that is red or hung on this host prints `UNMEASURED NULL` / `BASELINE FAILS: UNMEASURED on this host`, rc 3, never a kill.
- `--pin-only REVIEWED HEAD` (carry 2) is rc 0 when every commit between them is github-actions[bot]'s single-parent `ci: pin killed mutants` commit touching only `tests/mutation_budgets.json` or `tests/mutation_ledger/`.
- `tests/mutation_table.py --pin-killed` is scoped by default: under `--scope changed` its drivers are `closure.select`'s run set for the diff (`--scope full` keeps every reaching closure). It refuses to write pins when HEAD moved while it measured (`head_moved`, `PIN KILLED REFUSED`, rc 2).
- `.github/workflows/tests.yml` (code-owned): `tests / mutation` passes `--budget-minutes 120` under its 160-minute timeout, so `drive_pool` admits mutants by measured driver seconds instead of being cancelled.
- `dev/audit/harnesses/mutation_block_share.py` is the before/after enumerator for this group's outcome measure.

Decisions:
- Carry 0's prototype (rules A, B and C over the body) is under `$HPO_STATE_DIR`, which this cloud seat does not have. Rules A and B are therefore built as the brief states them: the killing check is changed by the diff, and green on the head. B is extended with the inert edit, because "a test that fails on any change" is the RCA's vacuous shape and a green head alone does not exclude it.
- Rule C stays advisory. No false-positive count over the round's merged pull requests exists for it: their bodies name mutants in prose, not as `--mutant` or spec input the probe can replay.
- The tests.yml budget is 120 of 160 minutes, the ratio the pins step uses (260 of 340).

## Head

b1ffebeb56494e8ac328be20f6b1e4efa8066e87, merge base 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc (origin/main at measurement), 2026-12-02T19:31Z.

## Mutation proof

- **`tools/audit/seat/mutant_run.py`**, every mutant its own diff draws, against its own self-test:
  - Command: `python3 dev/audit/harnesses/mutant_run_diff_shards.py 95e30c6d40...c370bf7266 $i 4` for i in 0..3.
  - Result at c370bf7266: 376 mutants, 305 KILLED, 71 not killed, 0 FORKCAP.
  - Three non-equivalent survivors were killed after that pass, by checks added at 9635751960 and bbe2f5531a. Each was re-run as a spec mutant, `mutant_run.py --spec <3 entries> --cmd 'python3 -I tools/audit/seat/mutant_run.py --self-test'`:
    - `L597_level_minus_2`: KILLED, by "LINE_REVERT: `from .. import mod as m4` in pkg/sub resolves two levels up to pkg/mod.py".
    - `L804_end_guard_off`: KILLED, by "probe: a diff end spelled other than HEAD, even HEAD's own sha is refused, rc 2, nothing run".
    - `L818_return_del` survived that run, because the probe then crashed with the same stdout and rc. With the `Traceback` clause added at bbe2f5531a, the same mutant fails "probe: rule B: with the fix reverted the changed test is red on the head, so every kill is VACUOUS and nothing more runs (null control)" (re-run in an archive copy: `123 checks, 1 failed`).
  - The first pass, at b181ba808d (347 mutants, 82 not killed), named the gaps that c370bf7266 closed:
    - the three import forms;
    - def, assignment and import definitions;
    - the comment-only skip and the non-compiling skip;
    - the cross-file order and one read per hunk;
    - the HAND-OWED exit;
    - the probe's refusals and `--in-place`;
    - pin-only's unreadable range.
    The rest are under `## Unpinned sites`.
- **`tests/mutation_table.py`**, by hand, with `PYTHONPATH=tests/hastub python3 tests/entities.py`:
  - `head_moved`'s body replaced by `return None` fails `--pin-killed refuses to write pins when HEAD moved under the run`; restored, it is `ok`.
  - The intersection `allow = [s for s in allow if s in gate]` replaced by `pass` fails the wiring predicate of `--pin-killed is scoped by default: under --scope changed its drivers are the scoped gate's selection`. That was run standalone, then restored; at the head the check is `ok` in entities.py.
- **`.github/workflows/tests.yml`**: a workflow argument has no local mutant. Its control is the measured CI history under `## Figures`, where the job without the budget was cancelled at its timeout.

## Null control

- `python3 -I tools/audit/seat/mutant_run.py --self-test` carries each control as a check:
  - "probe: the fix reverted, killed by the test the diff added, is a PROOF, rc 0 (null control)"
  - "probe: the fix perturbed (9 to 8), killed by the changed test, is a PROOF with no advisory (null control)"
  - "probe: rule B: with the fix reverted the changed test is red on the head, so every kill is VACUOUS (null control)"
  - "LINE_REVERT: a diff with no production line yields no revert mutant (null control)"
  - "diff: pure additions yield the six line operators, and no LINE_REVERT (null control: no base line to restore)"
  - "pin-only: a pin-subject commit touching production MOVES the diff, rc 1" and "pin-only: the same ledger commit by anyone but the bot MOVES the diff, rc 1"
- Unmodified tree: at the merge base, `mutant_run.py --diff` has no LINE_REVERT and no `--probe`. A `--max-mutants` cap takes the first mutants in file and line order, and the timeout is the constant 600 s.
- `mutation_block_share.py --prefix refs/nothing/` (no verdict refs) prints `no verdict under refs/nothing/` and exits 2, never a zero share.

## Figures

- Fix-review blocks whose class names the mutation proof, before this change. Instrument: `python3 dev/audit/harnesses/mutation_block_share.py --since 2026-11-15T05:22:47Z --until 2026-12-02T16:49:00Z`, after fetching the verdict, review and probe refs as its docstring says.
  - Result: 665 verdicts, 228 blocks, 60 mutation-class (26.3% of blocks).
  - Round trip to the next verdict at another head: n=59, median 243.2 min, 1 with none yet.
  - Rule: one event per (PR, head, verdict, class) at its earliest commit time; the classes are mutation-vacuous, mutation-survivor and mutation-survivors.
- The same instrument with `--since 2026-11-29T16:49:00Z --until 2026-12-02T16:49:00Z` gives 119 verdicts, 34 blocks, 4 mutation-class (11.8%), round trip n=4, median 201.6 min.
- The after figure is owed by the same command once the probe is in use. Its window starts at this pull request's merge.
- `tests / mutation` job duration, for the pull-request runs of the CI code workflow created 2026-11-28 to 2026-12-02 (420 runs). Instrument: `gh api repos/tvofi/heatpump_optimizer/actions/runs/<id>/jobs?filter=latest`, keeping jobs named `tests / mutation` that completed and were not skipped; duration is completed_at minus started_at.
  - Maximum per day: 160.3 min on 11-28, 160.2 on 11-29, 160.3 on 11-30, 97.4 on 12-01, 89.0 on 12-02.
  - Runs whose only non-skipped mutation job was cancelled at 160.x min (the 160-minute timeout): 46117021065, 46131986115, 46132848964, 46155232043, 46156101513, 46169931001 (11-28), 46277552960 (11-29), 46378130860 (11-30).
  - Null control: the median job lasted 1.4 min on 11-29 to 12-02, so the timeout is a tail, not every run.
- `python3 -I tools/audit/seat/mutant_run.py --self-test`: `123 checks, 0 failed`, 0 skipped, about 38 s per run on this host.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tools/audit/archscore/score.py --diff 95e30c6d40`: `Architecture score: dS +0.0000 NULL` (no scored production module changed).
- `python3 tests/closure.py select --diff 95e30c6d40`: `MODE: FULL`, because `.github/workflows/tests.yml` changes the gate itself. Run here: `PYTHONPATH=tests/hastub python3 tests/entities.py` (`ALL 2853 ENTITY CHECKS PASSED`) and the mutant_run self-test; the rest is CI's.

## Red checks

- `machinery_ratchet` target (`prepr.sh`'s machinery step): inherited from main, not made by this branch, and cleared by #4012. Main itself refuses it. `python3 tools/audit/machinery_ratchet.py --check --base origin/main --head origin/main` at origin/main b622014654 prints `FAIL target nonproduction_merges 453 <= 430 + band 5 (296 merge(s) past anchor b3831ff64eca, 48 down per 290)` and `machinery_ratchet: refused`. This branch makes no raise and no exemption for it.

## Unpinned sites

Each not-killed mutant of the second pass (71), by category, at c370bf7266:
- Killed later by a spec run (3): `:597 CONST_SWAP`, `:804 GUARD_OFF`, `:818 RETURN_DEL` (see `## Mutation proof`).
- Equivalent, output and rc unchanged:
  - `flush=True` to `False` at `:461`, `:741`, `:817`, `:828`, `:836`, `:838`, `:840`.
  - A counter read only for truthiness, `+= 1` to `+= 2`: `:740`, `:827`, `:831`, `:835`.
  - `str.replace(old, new, 1)` to `2` on an `old` that `load_spec` refuses unless it occurs exactly once: `:467`, `:786`.
  - `split("#", 1)[0]` to `split("#", 2)[0]` (same first field): `:566`.
  - `lines[n - 1]` to `lines[n - 2]` at `:626`, read only for its line ending, which is `\n` on both lines.
  - A trailing `return None` deleted, which falls through to the same None: `:334`, `:860`.
- Equivalent by the next statement: `:763 GUARD_OFF` and `:764 STMT_DEL` (`diff_files` ignoring a failed `git diff`). `added_lines` runs the same range on the next line of `run_probe` and refuses it, rc 2.
- In `_revert_probe_checks` and `_self_test` (48): 32 STMT_DEL, 11 CALL_DEL, 2 CMP_BOUND, 2 CONST_SWAP, 1 LINE_REVERT. Each deletes or loosens one `check(...)` of the self-test itself, so the self-test stays green by construction. What those checks pin is proven by the production-region kills above. Answered here (`fixer.md` step 2: `tools/` has no mutation-autofix lane).

## Forward-carry

- The `fixer.md` step 2 sentence the new operator and probe need is policy and R11-CARRY-FIXER-CONTRACT's file. Proposed text: "Name the fix's own revert: `mutant_run.py --diff <base>...HEAD --list` draws each 1:1-modified line as `LINE_REVERT`, first in the list; run `mutant_run.py --probe --diff <base>...HEAD --mutant '<file>:<line> LINE_REVERT' --cmd '<the killing check>'` and paste its `PROOF` line. A `VACUOUS` line (rule A: the check names no file the diff changed; rule B: it is red on the head or on an inert edit) is no proof, and a `HAND-OWED` revert is mutated by hand." The control: the self-test's probe arms above. Carry: R11-CARRY-FIXER-CONTRACT
- `--pin-only` is built and self-tested, but the review-event gate does not call it yet. Wiring it in, so a mutation-autofix pin commit does not re-run review on unchanged code, is CI machinery. Carry: R11-CARRY-MACHINERY-CHECK

## Friction

none
