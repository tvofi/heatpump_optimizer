The scheduled `dependency-graph.yml` job `check` has been red daily since 2026-12-08 (runs 47996570012, 48238555749, 48482116119, 48723126814; last green 47758498926 on 12-07). Cause: merge 084d325e (#4176, 2026-12-07 19:12Z), the only push to main that week changing `tests/requirements-*.txt`, started no run of this workflow; every other push workflow at that SHA (CI, Nightly, Merge main) ended `startup_failure` at 19:15Z, as did those of e55e4ede at 19:16-19:18Z, and Dependabot's own graph job for it (run 47899532684) is still `queued`. No `.github/` file changed between 9b2f6732 and 86974a4c, whose runs at 20:06Z started normally, so the lost event is GitHub-side. The graph therefore kept the 2026-11-30 user snapshot (run 46365688786), which outranks Dependabot's.

The submit job now runs on every event, including the daily schedule, after `check`. `check` still reads the graph first, so it measures what the last submission left. Submitting daily bounds a lost push event to one red check, repaired in that run. Merging this PR is itself a push touching the workflow's `paths:`, so its `submit` run re-ingests the current locks.

## Head

`2980dbab35146b27dfcccd3ab1094c1d4dd424ab` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4241.md`. The authored code head is `67d2e0b11cf57516e03d4d728743c38a44b8b43c`.

`feb4cc7a6a4d70ea6842370a357ea8b9dd33de77` merges origin/main `e6591256e9` into the authored code head `67d2e0b11cf57516e03d4d728743c38a44b8b43c` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

67d2e0b11cf57516e03d4d728743c38a44b8b43c, merge base 9fcab2c0e8157314b64b189c7b084859d300a86b (origin/main at 2026-12-11T07:44Z).

## Mutation proof

Hand mutants (the workflow is not a `.py` file, so `mutant_run.py --list` draws none on it), with the killing check `python3 -I tools/pr/depgraph.py --self-test`:
- `.github/workflows/dependency-graph.yml` submit `if:` reverted to main's `if: github.event_name != 'schedule'`: `FAIL  workflow: the daily run submits after check (a lost push event, 084d325e): False != True`, `24 checks, 1 failed`.
- `needs: check` deleted: the same row FAILs, `24 checks, 1 failed`.
- Main's whole workflow file at the head's `depgraph.py`: the same row FAILs, exit 1.

`mutant_run.py --diff 9fcab2c0e8157314b64b189c7b084859d300a86b...HEAD --cmd 'python3 -I tools/pr/depgraph.py --self-test'` draws 9 mutants on `tools/pr/depgraph.py`; 7 are killed and 2 survive (see Unpinned sites).

## Unpinned sites

- `tools/pr/depgraph.py` `self_test` CALL_DEL on the `ok("workflow: the daily run submits after check ...")` row, and STMT_DEL on its null-control row: deleting a self-test assertion row deletes the detector itself, which nothing outside a row count can observe. Each row's predicate, `schedule_submits`, is killed (RETURN_DEL, CONST_SWAP and STMT_DEL on its lines all fail the self-test). `tests/mutation_table.py`'s triage key admits only `custom_components/`, so this is answered here. Carry: dismissed: a self-test row's own deletion, the shape every instrument's self-test has

## Null control

- At origin/main (9fcab2c0e8157314b64b189c7b084859d300a86b): `depgraph.py --self-test` on main's workflow FAILs the new row (above). The head passes `24 checks, 0 failed`.
- Live SBOM fetched 2026-12-11 (`gh api repos/tvofi/heatpump_optimizer/dependency-graph/sbom`), `python3 -I tools/pr/depgraph.py check --sbom <it>`: `STALE`, pypi 15 missing and 15 stale, exactly the list in the scheduled run. That is the pre-merge state. The post-merge `submit` push run, then the next 05:41Z `check`, is the run that reads 0 missing and 0 stale.
- Scoped scripts, `PYTHONPATH=tests/hastub`: `tests/harness_headers.py` prints `ALL 112 HARNESS HEADER CHECKS PASSED`. `tests/entities.py` prints `4 of 3073 ENTITY CHECKS FAILED`, and all four are the features freeze: `tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records`. The cause is main's own: `git diff --quiet origin/main HEAD -- tests/` holds, and at origin/main 9fcab2c0 `git show origin/main:tests/features.py | wc -l` prints 106245 against `lines` 106244. A `tests / fast` red from it at this head is inherited, not this diff's.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `vacuous_probe.py`: `PASS -- 0 changed production file(s)`. `mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`. `features_plan.py` is not touched, so the 40-word sentence check has nothing to shorten.

## Figures

- Runs of the workflow: `gh api "repos/tvofi/heatpump_optimizer/actions/workflows/dependency-graph.yml/runs?per_page=15"`. No run exists for 084d325e; the last `push` run is 46365688786 (2026-11-30).
- Runs at 084d325e: `gh api "repos/tvofi/heatpump_optimizer/actions/runs?head_sha=084d325eb654565e7e1f928cd03b56ee175ce058"`: 3 `startup_failure`, 1 Dependabot graph update `queued`.
- Lock-touching first-parent pushes since 11-25: `git log --first-parent origin/main --since=2026-11-25 -- 'tests/requirements-*.txt'`: 084d325e and 3bc15979. The latter's submit run is 46365688786, green.
- Scope: `python3 tests/closure.py select --diff 9fcab2c0e8157314b64b189c7b084859d300a86b`: `MODE: SCOPED -- 2 script(s) run` (`tests/entities.py`, `tests/harness_headers.py`).

## Root cause

- Cause: a GitHub Actions delivery failure dropped the one push event that would have re-submitted the pip snapshot (084d325e, 2026-12-07 19:12-19:18Z, every push workflow `startup_failure` or absent). The submit design fired once per lock-touching push, with nothing to retry it.
- Process state: (c). The process (submit on push, check daily) was followed and did not produce the intended result: one lost event left the graph stale indefinitely, because nothing re-submits until the next lock change. The daily check caught it within about 10.5 h, as designed, but has no repair arm.
- Countermeasure: the daily run re-submits after checking, so the system converges. Standing cost is one extra job of about 15 s per day. Cost of the defect: 4 red days so far, plus this hotfix seat, plus Dependabot alerts that would be raised against versions main no longer pins. P(recurrence) is at least 1 per 2 known instances (r10's lost Dependabot job, this lost push). The cost test holds. The detector is the self-test row, shown failing on main's workflow and passing at the head.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

