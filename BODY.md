Hotfix for main's red required `gate` at 456613c0cf: its `codeql / Analyze (python)` job (141380292213) was cancelled at the python leg's 120-minute cap in `.github/workflows/codeql.yml`, mid-evaluation. No single merged diff caused it: main's recent push runs show the python leg repeatedly reaching the same cap (the workflow header carries the job list and its enumerator). The full push-leg extraction of `tests/` and `dev/` plus its query evaluation has outgrown the cap.

The change raises the python matrix timeout to 180 and re-derives the header comment from main's push jobs; `tests/entities.py`'s `_PY_WORST_CASE_MIN` moves to the first whole minute past the old cap (121). The actions and javascript-typescript legs stay at 45.

Proof is the first main push run after the merge finishing `Analyze (python)` under the cap: this PR's own pull_request leg ignores `tests/` and `dev/` and cannot show it.

## Head

18c3ee60bc672346b9bff930da16ce6c20538c3e

## Mutation proof

Reverting the python cap to 120 makes `tests/entities.py`'s check "codeql.yml's analyze cap is per leg: python clears the measured worst case, the others stay at 45" go red (python below `_PY_WORST_CASE_MIN`), reproduced with a standalone replica of that check's predicate against the edited workflow.

## Null control

Raising the actions leg to 180 alongside the fix also reds the same check (a blanket raise is refused; the other legs must stay at 45). The unmodified tree at 456613c0cf keeps python at 120, which is the cap main's push job hit.

## Figures

none

## Red checks

`gate`: red on main because the required `codeql / Analyze (python)` was cancelled at its timeout. Cheaper detector: none exists; only a full push run on main extracts the whole python path set, and no check in the tree reads the python leg's duration against its cap.

## Forward-carry

The recurring python-leg timeout (third cap raise) owes a root cause per `dev/governance/rules/defect-root-cause.md`, landing in `dev/governance/roles/root-cause.md`'s process. Carry: dismissed: queued as round-end proposal P-R11-CODEQL-PY-TIMEOUT-RCA

## Friction

none
