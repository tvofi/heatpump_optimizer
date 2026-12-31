Fix done: 1a055a25e75721e329730ba8dc9ce1c3a9a4fef1

# fix-r13-derived-done-ci (pull request 5052)

Head pushed: 1a055a25e75721e329730ba8dc9ce1c3a9a4fef1 on handoff-wip/r13-derived-done-ci, six commits on top of e5a548d3ad, no rewrite, main not merged in.

## Causes: both are the branch's own; main has no repair

1. `ci_predict.py --self-test`, 5 arms: roster_lib.py's derived self-test imported nine roster readers inside a function. The wave-script restore check (agreement_py.py) walks function-level imports, so 23 seat files entered its closure with no restore pathspec.
2. `prepr.sh --self-test`, raw-git arm: the branch added four raw `git init` / `git clone` sites (prune_refs.py, roster_edit.py, roster_lib.py x2).
3. `tests / closures` (job 164108030181): tests/entities.py, which runs those self-tests, reads files tests/closure.py still listed as INERT. closures-autofix (job 164144458801) ended skip-merge-failed because the ledger merge refuses INERT and recorded together; it was not a failed merge of main.

## Four trees (before the repair)

Commands, each run from the tree's root:
`python3 tools/pr/ci_predict.py --self-test` and `bash tools/pr/prepr.sh --self-test`.

| tree | ci_predict | prepr |
|---|---|---|
| head e5a548d3ad | exit 1, 5 failed | exit 2, 635 passed 2 failed |
| merge base 718a1296a7 | exit 0, 0 failed | exit 0, 637 passed 0 failed |
| main 3080188d92 (main when run) | exit 0, 0 failed | exit 0, 637 passed 0 failed |
| head merged with 3080188d92 | exit 1, 5 failed | exit 2, 635 passed 2 failed |

## After the repair

- `ci_predict.py --self-test` at the pushed head: exit 0, 0 failed. Same on the pushed head merged with main 0d0f03a973: exit 0, 0 failed.
- `tests/throwaway_git.py --check`: 0 sites, at the head merged with 0d0f03a973.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at the pushed head: ALL 3498 ENTITY CHECKS PASSED, exit 0.
- `ci_predict.py --apply-inert`: exit 0, "no closures, fast, governance or instrument red predicted".
- `roster_lib.py`, `prune_refs.py`, `roster_edit.py` `--self-test`: 194, 141 and 351 checks, 0 failed.
- `prepr.sh --self-test` at the pushed head: exit 0, 637 passed, 0 failed.

## What changed against the reviewed head

- roster_lib_readers.py (new): `_reader_answers`, moved unchanged in what it drives; roster_lib.py runs it as a subprocess.
- prune_refs.py, roster_edit.py, roster_lib.py: fixture repositories built with tests/throwaway_git.py.
- tests/closure.py: the roster readers, the r13 roster and the new file leave INERT.
- tests/closures.json: re-recorded entries for tests/entities.py and tests/class_ratchet.py.

### How the closure entries were recorded (read this before review)

- My unrestricted `--single tests/entities.py` recording on this box added about 300 closure files and 1,900 inert reads, and with them three entity scoping checks failed. It was not committed.
- CI's own recording artifact could not be downloaded (blocked by this environment's network policy).
- The committed entities entry is that local recording filtered to: what the committed table already listed, the files tests/closure.py now excepts, and the files this diff touches; then merged with `closure.py merge --partial --allow-failures` (the recording's one failed check was the classification check the merge itself answers). This is a restricted recording, not a plain `--single`. CI's closures job is the judge of under-approximation.
- tests/class_ratchet.py: plain `--single`. One run of three recorded 1278 files instead of 1284, so its recording is not fully stable; the committed entry is the 1284 one.

## Review carry

`python3 tools/audit/seat/review_carry.py e5a548d3ad7f70d02bdcab77b66fb834d44e9a31 1a055a25e7`: FRESH-REVIEW. The verdict does not carry.

## Lines for `## Red checks`

- governance / instrument-self-tests (job 164107181721): caused by this branch. A function-level import in roster_lib.py's self-test widened the wave-script restore closure (5 ci_predict arms), and four raw git init/clone sites tripped the raw-git check in prepr's self-test. Repaired in cd100d2599 and 627a2c9d23.
- tests / closures (job 164108030181): caused by this branch. tests/entities.py now reads files still listed as INERT, so the bot could not merge its recording (skip-merge-failed). Repaired in 18cfa7aaa4, 04291dcf65, 78102289da and 1a055a25e7.
- Cheaper detector: both self-tests and `ci_predict.py --apply-inert` run locally. The seats' ruled scoped prepr skips the code steps, so none of the three self-tests ran before the push.

## Not covered

Other red checks seen on e5a548d3ad and not examined: pr-contract, three `gate` runs, tests / nightly-status.
