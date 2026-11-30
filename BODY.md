hotfix: the CodeQL Python push leg ignores tests/features.py (r11-hotfix-codeql-python)

`codeql / Analyze (python)` is a required context (`merge_train.py owed-reds` lists it).
#3966 raised its cap from 120 to 165 minutes; the cap did not hold. Every analyzed
python push job on main since then was cancelled at 165 minutes: main bf747c89da
(#3966's own merge), fd489d1698 and 908956ba3c (run 46375732503, job 141720450998,
"The job has exceeded the maximum execution time of 2h45m0s"). In each, the
extractor spent 3197-3299 s of its 3303-3343 s total on one file,
`tests/features.py` (about 105,800 lines, 4.7 MB), and the query evaluation then
sat at `[6/52]` for over 105 minutes until the cap. The same shape is in main
1d9255838f's job (features.py 3359 s of 3422 s, 6/52 when superseded). The file's
size is flat over its last eight commits on main, so the cap is not chasing growth
that a further raise would catch up with: the evaluation over this one module is
what does not finish.

The change: the full-run paths-ignore list (every leg, every non-PR run) gains the
exact path `tests/features.py`; the pull request's python list (already ignoring
`tests/**`) keeps its shape, the full list plus `tests/**` and `dev/**`. dev/ and
the rest of tests/ stay in main's push analysis. The cap stays at 165 until jobs
without the file are measured. `tests/entities.py` pins it: a new check reads the
full-run list's non-`.js` entries as exactly `["tests/features.py"]`, and the
JS-parse check is narrowed to the `.js` patterns it exists for.

Pending owner confirmation: the workflow's own comment said "The structural cure
(splitting tests/features.py, or narrowing what the push leg extracts) is an owner
ruling, not this cap" (r11-hotfix-codeql-python-hang). This narrows what the push
leg extracts by one test module, so it needs that ruling (or the mandate in force)
before it merges.

## Head

9bbd0a142e3766687aeb3d83305687275871c8db, measured on origin/main 908956ba3c at 2026-11-30T12:32Z.

## Mutation proof

Deleted the fix's workflow line (`.github/workflows/codeql.yml` restored to
origin/main 908956ba3c, `tests/entities.py` at the head) and ran
`PYTHONPATH=tests/hastub python3 tests/entities.py`. Red:

    FAIL codeql.yml: every run ignores tests/features.py, and no other Python path outside a pull request's leg  [full-run list=['.claude/workflows/*.js']]

Restored; the same check reads `ok` at the head. The second red in that run
(`a measured script's late-writing descendant is waited for, not recorded as
nodata`) reads FAIL at the head too: it is independent of this diff (below).

## Null control

origin/main 908956ba3c, the unmodified tree: its full-run list is
`['.claude/workflows/*.js']` (the mutant row above, which is that file), so
every non-PR python leg extracts `tests/features.py`, and its three push jobs
under the 165-minute cap were cancelled at it. The PR leg's selection is
unchanged by this diff: the existing anchored-shape check, which evaluates the
guard for every event x leg (push, pull_request, merge_group, dispatch with and
without `pr`), reads `ok` at the head with the PR list equal to the full list
plus `tests/**` and `dev/**`.

## Figures

- Python push jobs on main and their outcome: `gh api "repos/tvofi/heatpump_optimizer/actions/workflows/ci.yml/runs?branch=main&event=push&per_page=15"` then `gh api repos/tvofi/heatpump_optimizer/actions/runs/<id>/jobs?filter=latest` per run, job `codeql / Analyze (python)`, duration completed_at - started_at. Under the 165 cap (sha includes bf747c89da, checked by `git merge-base --is-ancestor bf747c89da <sha>`): bf747c89da, fd489d1698, 908956ba3c all `cancelled` at 165.1 min. The analyzed jobs before them at the 120 cap (167c12567e, c0dd3f3f2d, ba5227b325, 7a9d34db47, da9dee363d, 14c2dbc9fb) all `cancelled` at 120.1 min. The `success` rows in the same window (afff05dd96, 3bc1597933, 4c44f71788, 0f055174c6) are light pushes whose leg skipped, 19-21 s.
- Extraction share of tests/features.py: `gh api repos/tvofi/heatpump_optimizer/actions/jobs/<job>/logs` grepped for `tests/features.py in` and `Processed .* modules`: job 141720450998 (908956ba3c) 3196987 ms of 3303.01 s for 2821 modules; 141716422850 (fd489d1698) 3250597 ms of 3343.55 s; 141716591608 (bf747c89da) 3299176 ms of 3340.86 s; 141483050113 (1d9255838f) 3359189 ms of 3422.23 s for 2807 modules.
- Evaluation stall: the same logs grepped for `/52 eval` and `##[error]`: the last progress line is `[6/52 eval 3...s]` in all four, followed only by the cancel: 09:42:12Z to 11:30:32Z (908956ba3c), 09:37:50Z to 11:25:11Z (fd489d1698), 09:38:44Z to 11:26:22Z (bf747c89da).
- tests/features.py size flat: `git show <c>:tests/features.py | wc -lc` over `git log --format=%h -8 origin/main -- tests/features.py`: 105810-105814 lines, 4682648-4684420 bytes.
- Required context: `python3 tools/audit/seat/merge_train.py owed-reds` lists `codeql / Analyze (python)`.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 3 script(s) run, 33 scoped out` (doc_claims.py, entities.py, harness_headers.py).
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 445 checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`: `ALL 112 HARNESS HEADER CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at the head: `2 of 2823 ENTITY CHECKS FAILED`, every `codeql.yml` check `ok`. The two reds: `a measured script's late-writing descendant is waited for, not recorded as nodata` (also red in the mutant run, so not this diff's; a local timing arm, CI is the authority) and `hb:positive_control survives one hung py-spy sample` (a py-spy timing arm that passed in the mutant run).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- Not measured: a push leg without the file. No local CodeQL CLI exists, and a PR run ignores `tests/**`, so it cannot measure it; the first push to main after the merge, or a `ci.yml` dispatch on this head with `pr` empty, is the measurement. The 165 cap stays until then.

## Red checks

none at the handoff. The defect this fixes is a red on main
(`codeql / Analyze (python)`, cancelled at the cap). Cheaper detector: none
exists locally (no CodeQL CLI in the seat or the local toolchain; the PR leg
ignores `tests/**`, so no PR run can measure the push leg). The root-cause seat
(`defect-root-cause.md`, run separately) owns the process state; a candidate is
that #3966 raised the cap without reading the evaluation's progress line
(6/52 at cancel on b34a7a2386), which already showed a stall rather than a
tail.

## Forward-carry

none

## Friction

none
