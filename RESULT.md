Fix stopped: a `blocks.py` that is green only when the whole script is green saves no useful time, so the group should drop this part

# fix-r13-ci-time-4

| part | head | state |
|---|---|---|
| the three notes | `3ed2458768ee7a2e8758b5c4382ce1450415bfcc` on refs/heads/handoff-wip/r13-ci-time-notes | ready, on main `0d0f03a973` |
| `blocks.py` | none; refs/heads/handoff-wip/r13-ci-time-4 was not made | dropped by the brief's rule 3 |

**The decision:** `tools/ci/blocks.py` cannot carry a split test script without either hiding a red or refusing nearly every run. I measured the refusal first, and the result made the repair pointless. So **steps 2 and 4 of the brief were not done**: no repair of the five findings, no new selftest, no ten planted faults.

## Why

**1. The gap is wider than the review found.** The script does not have to be edited. If only the code under test changes, and it now leaves something behind (a constant, a table entry, an environment variable), the whole script is red while all lanes and `join` are green. That is 3 of 3 planted changes, each with and without `--no-inputs`. The controls behave: unchanged and harmless code is green, a plain fault is red (`harness/prod_change.txt`).

So a recording says nothing certain once the script **or anything it reads** has changed. The program must refuse in both cases.

**2. That refusal covers nearly every run.** Last 150 merges on main, with each script's files taken from `tests/closures.json` (`harness/usable.txt`):

| script | runs that need it | only its own text changed | something it reads changed |
|---|---|---|---|
| `tests/features_plan.py` | 60 | 2 | 58 |
| `tests/features.py` | 68 | 1 | 67 |

With an unchanged script and unchanged code, the recording already is the whole run, so lanes add nothing.

**3. Watching instead of refusing does not help either.** A lane could look for what each statement leaves behind, and every lane would then run the statements that leave something. Most slow statements do, because the integration keeps many tables for the whole process (`harness/bound.txt`):

| script | slow statements that leave something | time every lane must run | most that four lanes can win |
|---|---|---|---|
| `tests/features_plan.py` | 128 of 195 | 85 % | 2.8 of 33.1 min |
| `tests/features_actuation.py` | 82 of 85 | 97 % | 0.1 of 6.8 min |
| `tests/features_cycle.py` | 5 of 10 | 34 % | 0.1 of 0.25 min |

- These are upper limits: links between statements, cheap statements and the cost of looking are left out.
- Looking is not cheap. My probe spent about 10 minutes on the 6 minutes of `tests/features_actuation.py`. It is a simple probe; a better one would cost less.
- Control: the probe names all three planted leftovers and nothing in the four sections that change nothing. In the section that patches a constant and puts it back it shows both statements, and the table does not count those (`harness/control.txt`).

## Time won, per script, four lanes

| script | whole | script and code unchanged | script edited, code unchanged | code changed |
|---|---|---|---|---|
| `tests/features_plan.py` | 33.1 min | 24.0 min, but the recording has already run it | refused if the edit leaves something; else at most 24.0 min | refused: 0 |
| `tests/features.py` | 35.3 min | 0: `join` refuses it for its three known leaks | 0, same reason | refused: 0 |

Spread over the 60 runs that need `tests/features_plan.py`, the two possible ones give at most 0.8 minutes a run. Minutes were taken with several runs on four processors: the whole plan script used 25 minutes of processor time. The shares are safer than the minutes.

## What would change this

Exempting the test store, the reads in flight and two solver memos by hand lowers the share every lane must run to 41 % (`features_plan.py`) and 35 % (`features_actuation.py`). The limit then rises to 14.5 and 2.5 minutes, before the cost of looking. I did not take that road: it is the list of special cases the brief advises against, and the test store is one of the three known real leaks in `tests/features.py`.

Carry: R13-OWNER-CI-TIME

## The notes branch

- Cherry-picked from `e9749ccd95` without conflict; `blocks.py`, its CI step and its table entry are not in it. `BODY.md` and `TITLE.txt` are on this ref.
- `tests/closure.py selftest`: 188 of 188. With the refusal removed, only the new case is red.
- `tests.yml`, the dispatched `skip` arm run in a shell with git's fetch and Python stubbed: `HEAD: unbound variable` on main, rc 0 on the branch.
- `tests/structure.py` and `rules_sync.mjs --check` pass.
- `prepr.sh`, scoped, code steps skipped: one refusal, the unticked licence box. Whoever submits must tick it.
- It needs the owner's review: `tests.yml` and one sentence in `ci-autofix.md`.
- The red history was not read here, and nothing ran on GitHub.

## Not covered

- Point 3 was not measured on `tests/features.py`. I stopped that probe, as points 1 and 2 already decide it.
- The review's case on the real script was not run again. Its own log shows it.
- For the two merges that changed only the text of `tests/features_plan.py`, I did not check whether the edits leave something behind.
- `tests/features_plan.py` was probed as four lanes to save time, the others whole.
- One check of `tests/features.py` failed in my timing run ("_bootstrap drops the package directory so datetime is stdlib"). I had put `custom_components` on the import path, which is most likely why. I did not run it again without that.
- The harness scripts expect their recordings in a folder `work/`; those files are too large to publish.
