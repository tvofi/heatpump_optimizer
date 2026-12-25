Fix review: merge ac80e01d5ca835bc3cd1f8157ad88eebb549fcfc
pending-ci: gate

The change from 121a35d6 (verdict: `probe/pre-batch-tools-121a35d6-local`) to this head: the merge of main ab7f45c2 (3b129a02) and one commit in four files. The earlier verdicts stand for the rest.

## The merge

It equals the automatic merge with this repository's merge drivers, file for file. It brings the v11.2.0 stamp and nothing else: eight files, none under `tests/` outside the two claim files. Both claim files, the version files, the release notes and the D6 register are main's own.

## The last commit

- `tools/audit/seat/beat_jobs.py`: `selftest_wiring.wired()` returns a pair of sets of full paths since this batch, and `darwin_instruments` still read it as one set of short paths. Before the commit it returned 0 scripts; at this head 117 of the 117 seat scripts that self-test. `beat_jobs_selftest.py` exits 0, its two checks of this filter included.
- `dev/audit/harnesses/r12_refusal_reach.py` and `tools/audit/classes/n_instrument_locator.py`: the scratch repositories are built with `tests/throwaway_git.py`. Its `--check` finds no raw site and no stale entry. The clone call, made with the harness's own arguments, gives a repository at the right commit. `n_instrument_locator.py --broken` still refuses the file by name.
- `tools/ci/shards.py`: `governance_cost.py` is listed as "fixture". The kind is right: the four lines that name the fast job are job listings inside its `self_test`, and nothing outside it matches that name. Without the entry the census check is red and names this file alone; with it 28 checks pass. `governance_cost.py --self-test` passes its 21.

## Findings

None.

## Results of the boxes

- At 121a35d6: `tests/entities.py` whole, all 3401 checks green; `tests/harness_headers.py`, all 119 green; `tools/policy/agreement.mjs`, no divergence. These close three points owed by the last verdict.
- At d731a13c: 147 of 150 self-test steps ran, four red. They are the four this commit answers.

## Not run, still owed before the merge

- Three steps no box has run: `batch_build_selftest.py`, "Refuse a self-test read set the committed table misses" and "Refuse a detached self-test whose status no step read".
- `tools/pr/prepr.sh --self-test` at this head. It was the fourth red; its cause, the raw repository builds, is gone, but the reviewer did not run it.
- `r12_refusal_reach.py` in full: it needs root on Linux. Only `--list` and the clone call were run.
- The closures recording. The 11092 inert reads from 99585f95 stay open until it is green.
  Carry: R12-CLASS-CLOSE-GOV

## Owner approval

The three policy changes the body lists, and the code-owned workflow and `tools/ci/` files, need the owner's approving review at this head.
Carry: dismissed: a condition of the merge, not of the code
