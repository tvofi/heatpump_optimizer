Fix review: merge 1a055a25e75721e329730ba8dc9ce1c3a9a4fef1

Round 7 of group R13-DERIVED-DONE, a delta round: e5a548d3ad..1a055a25e7, six commits. No blocking point. The merged tree below is this head joined with main 2362d358c0. Main has since moved to 2c64fe34c4, which also joins without a conflict.

**Before the merge:** pull request 5052 still stands at e5a548d3ad, and 1a055a25e7 has no CI run yet. The closures job has to be green at the new head. My recording supports the entry but cannot replace that job (question 3).

## The five questions

**1. Does a failing reader still fail the self-test? Yes.** I planted one fault at a time (`harness/plants.py`) and the unchanged file passes.
- A reader that takes the stage as written instead of the derived one: caught for all ten (beat_jobs, closeout, loop_ledger, the tick, prune_refs, round_metrics, sweep_gantt, replan on a file, group_costs, brief_lint).
- The new file ends early, has an import that does not resolve, prints nothing, or gives a wrong answer for one reader: all four caught.
- Not caught: the new file leaves a reader out, or answers with none. Note 1; it was the same before the move.

**2. Are the files in a measured closure? Yes, all 20.** Each is off INERT and in the entry of `tests/entities.py`, and my own recording reads each one. An edit selects `tests/entities.py` and `tests/class_ratchet.py`; an edit of the roster selects `tests/entities.py` alone (`harness/select.py`). Before the delta, none of the 20 was in any closure.

**3. Is a file missing from the filtered entry? None that this change causes, and none that CI's recordings see on main.** I recorded the script at this head on Linux with `derive_closures.sh --single` (exit 0, 4715 s).

| | files |
|---|---|
| in my recording | 1543 |
| in the committed entry | 1191, all of them in my recording |
| in my recording only | 352 (`harness/extra_reads.txt`) |

The 352 are 224 files under `dev/audit/rounds`, 54 golden fixtures, pictures, docs and budgets; beside them stand 10,074 unlisted reads of INERT files. The builder left out the same kind (about 300 and 1,900). I hold them to be an effect of these boxes and not a gap:
- **Main has the same entry without them.** Main's table lists 0 of the 352. More than ten CI jobs on recent heads recorded this script and ended "committed closures cover every file this run touched" (`harness/ci_rec.py`).
- **The delta does not read them.** Traced alone, the self-tests of roster_lib, prune_refs and roster_edit open 0 of the 352, and no file outside INERT that the entry lacks (`harness/own_reads.py`).
- **The cause is not found.** Git refreshing its index after a checkout explains 14 of them at most (`harness/racy.py`).

CI's log for e5a548d3ad names three files only, but it cannot show that nothing else was missing: the check stops at the first kind of fault. So I did not rest on it.

The entry of `tests/class_ratchet.py`: my recording reads 1161 files, all of them in the committed 1284, and the check passes. The other 123 are over-scoped, which is safe.

**4. Do the four fixture repositories still test what they tested? Yes.** The number of checks is unchanged: 194, 141 and 351. Four faults planted in what they test give the same failing check at e5a548d3ad and at this head (`harness/fixture_plants.py`): a shallow clone counted as whole (roster_lib and roster_edit), a missing origin/main not noticed, and prune_refs reading the file raw.

**5. On the merged tree:**

| command | result |
|---|---|
| `python3 tools/pr/ci_predict.py --self-test` | exit 0, 0 failed |
| `bash tools/pr/prepr.sh --self-test` | exit 0, 637 passed, 0 failed |
| `roster_lib.py`, `prune_refs.py`, `roster_edit.py` `--self-test` | 194, 141, 351 checks, 0 failed |
| `python3 tests/closure.py no-copies` | exit 0 |
| `PYTHONPATH=tests/hastub python3 tests/entities.py` | exit 0, all 3533 checks passed |
| `tests/throwaway_git.py --check`, `tests/structure.py`, `tests/layout.py`, `policy_lint.mjs` | exit 0 each |

Both changed closure entries join as the union of the two sides; nothing is lost. The delta touches no version, release note, production file, golden or budget.

## Notes

1. Note: test-gap: if `roster_lib_readers.py` leaves a reader out, the self-test passes with fewer checks, because it loops over whatever comes back. With an empty answer, all reader checks vanish and it still passes. At e5a548d3ad both faults pass too, so the delta did not cause this. One line closes it: compare the returned names with a fixed list.
   Carry: dismissed: the same gap stood at the last approved head
2. Note: closure: two INERT files are read by these self-tests and not listed as such: `tools/policy/legacy_control_files.json` (brief_lint, through roster_lib) and `dev/audit/rca/R10-N-log-flood.md` (roster_edit). CI's recordings have not named either. If the closures job does, `ci_predict.py --apply-inert` is the repair prepr names for it.
   Carry: dismissed: the closures job judges it and names any miss
3. Note: closure: a `--single` recording of `tests/entities.py` in a cloud box cannot be committed as it comes, and the next builder will meet the same. The rule text does not say so.
   Carry: dismissed: the builder's filter is stated and CI's job judges the result

## Commands

- `python3 harness/plants.py <worktree>...`; `python3 harness/fixture_plants.py <worktree at e5a548d3ad> <worktree at the head>`
- `./tests/derive_closures.sh --single <script> --record-only --out-dir <dir>` for both scripts, then `harness/compare.py` and `tests/closure.py check --in-dir <dir> --partial`. The check passes for class_ratchet. For entities it ends at the unlisted INERT reads, as expected from question 3.
- `harness/select.py`, `harness/own_reads.py`, `harness/racy.py`, `harness/ci_rec.py`, and the table in question 5. All harness files are mine, not the finder's.

## Not run

- The gate, `env_drift.py --all` and the mutation table: the delta reaches no solver, fixture or production file.
- The long self-tests and the two recordings were not repeated on main 2c64fe34c4.
- A recording of `tests/entities.py` at e5a548d3ad or on main in this box.
- The pull request's body and the red checks the builder lists as not examined (pr-contract, three `gate` runs, nightly-status). Red history was not read here.
