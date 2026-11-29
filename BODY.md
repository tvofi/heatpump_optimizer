Root-cause record `dev/audit/rca/r11-carries-open.md` for the 9 round-11 groups merged at stage `carries-open` (35 pending carries on 6 merged groups, 25 open issues on 6 merged groups) and for one round-12 group id created in the round-11 roster. Measured on the roster branch to `2a229c4189` and at `origin/main` `b34a7a2386`. The ref carries the document, its scripts and outputs under `dev/audit/rca/r11-carries-open/`, and one `rca` entry in `dev/audit/config/bugclasses.json`. No production code, test, tool or policy file changes. Leaves #3766, #3918, #3881 and the other 22 wired issues open.

Process state: (c). `postmerge.py` ran on every merge and printed `nothing owed` on 22 of 22 merges that left carries pending, because its `Carry N: built here|dismissed` grammar is used by 2 of 66 merged bodies and no contract, template or instrument tells a writer to use it. Class: `N-vocabulary-drift`, two instances (the merged body against the roster carry marks; the group id against round membership). Proposals P1 (postmerge owes each pending carry and held issue), P2 (one grammar in `roster_lib` with a `moved <GROUP>` arm, named in the PR template) and P3 (`append-group` refuses a later round's id) are for the round-end instrument triage and are not built here.

## Head

`36e13d7efc037663c825c2d1b32784500b81c261`

## Mutation proof

n/a: documentation change, no production or test code. The P1 overlay is the measured change, local only: `replay_postmerge.py` on `overlay/postmerge.py` marks 22 of 22 defect merges `OWED` where main's `postmerge.py` marks 0 of 22 (`replay_overlay_defect.out`, `replay_main_mod_defect.out`).

## Null control

12 merges with no pending carry: main and the overlay both owe 0 of 12 (`replay_main_mod_null.out`, `replay_overlay_null.out`). Control with 4 of 5 carries keyed on #3945: the overlay queues 4 marks and owes only carry[4] (`replay_overlay_control.out`). P3 shadow over the 25 `append-group` ops on the round-11 roster: 1 refused, 24 passed (`round_name_proto.out`).

## Figures

`35 pending carries on 6 groups, 25 open issues on 6 groups`: `python3 -I dev/audit/rca/r11-carries-open/census.py`
`23 merges with pending carries, median 24.9 h in carries-open`: `python3 -I dev/audit/rca/r11-carries-open/timeline.py`
`46 moved, 40 implemented, 12 dismissed hand marks`: `python3 -I dev/audit/rca/r11-carries-open/dwell.py`
`file-ownership forward: 6 unique owners, 3 wrong`: `bash dev/audit/rca/r11-carries-open/run_proto.sh`
`R12 group not-started 6.8 h`: `bash dev/audit/rca/r11-carries-open/r12_life.sh`

## Red checks

none

## Forward-carry

n/a: no live round-11 group owns the postmerge, roster_lib or PR-template seam (every live group is a product, owner or D3-pin group; the groups owning it are `deferred` or carries-open and take no carry), so this PR keeps each finding in its record and adds no destination. They are listed under "Kept in the record" below.

## Kept in the record

The producing PR keeps these findings; they sit in `dev/audit/rca/r11-carries-open.md` for the round-end instrument triage, with no destination named because none is live.

- P1, postmerge owes each undisposed carry and each held issue by name with its op; prototype `overlay/postmerge.py`; tooling freeze, so round-end instrument triage.
- P2, one `DISPOSED` grammar in `roster_lib` with a `moved <GROUP>` arm, and `.github/PULL_REQUEST_TEMPLATE.md`'s `## Forward-carry` naming the line; the template is policy, so the owner approves it before merge.
- P3, `append-group` refuses an `R<M>-` id with M above the roster's round unless `--reason` cites a dated owner deferral; prototype `round_name_proto.py`.
- Disposal of the 35 pending carries and 25 held issues at `2a229c4189` by the orchestrator, by hand, per section 8 of the document.
- `UNDISPATCHED` reads `carries-open` against `CARRY_DEST_CLOSED` as a second reading of the same stage; goes into P1's triage entry.
- `defect-root-cause` friction, `unenforced`: no contract, template or instrument a fixer reads names the `Carry N: built here|dismissed (KEY)` line that `postmerge.py` marks from, and 64 of 66 merged bodies with carries lack it. Covered by P2.

## Friction

n/a: the one friction event is kept in the record under "Kept in the record", with no live owner of the seam.
