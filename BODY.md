Root-cause record `dev/audit/rca/r11-carries-open.md` for the 9 round-11 groups merged at stage `carries-open` (35 pending carries on 6 merged groups, 25 open issues on 6 merged groups) and for one round-12 group id created in the round-11 roster. Measured on the roster branch to `2a229c4189` and at `origin/main` `b34a7a2386`. The ref carries the document, its scripts and outputs under `dev/audit/rca/r11-carries-open/`, and one `rca` entry in `dev/audit/config/bugclasses.json`. No production code, test, tool or policy file changes. Leaves #3766, #3918, #3881 and the other 22 wired issues open.

Process state: (c). `postmerge.py` ran on every merge and printed `nothing owed` on 22 of 22 merges that left carries pending, because its `Carry N: built here|dismissed` grammar is used by 2 of 66 merged bodies and no contract, template or instrument tells a writer to use it. Class: `N-vocabulary-drift`, two instances (the merged body against the roster carry marks; the group id against round membership). Proposals P1 (postmerge owes each pending carry and held issue), P2 (one grammar in `roster_lib` with a `moved <GROUP>` arm, named in the PR template) and P3 (`append-group` refuses a later round's id) are for the round-end instrument triage and are not built here.

## Head

`a81795d2de9a6ebccdfb1e9122401207946ba8b1` is this PR's head: `2a509d25d2` plus one commit that indexes `r11-carries-open` in `dev/audit/config/bugclasses.json` `_rca`.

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

- `governance / wave-script` (job 141405433739, head `2a509d25d2`): `fold_ledger: UNKNOWN-RCA: N-vocabulary-drift cites r11-carries-open, which _rca does not index`, 1 violation. Cause: the class's `rca` list gained `r11-carries-open` but `_rca` had no entry for it. Repaired at the head: an `_rca` entry (`instance-or-process`, status proposed, `in_tree_home` `dev/audit/rca/r11-carries-open.md`); `python3 -I tools/audit/fold_ledger.py check` went from 1 violation to 0 locally. Cheaper detector: `prepr.sh` already runs `fold_ledger.py check` (line 4707), so this is its lane; it was not run before the handoff. Carry: dismissed: repaired in this pull request.
- `gate`: red only because `governance / wave-script` is; same repair.
- `governance / wave-script` (job 141387528375, head `ba4b9a0cda`): `RESULT divergent=0 unregistered=1`, `AGREEMENT REFUSED`. Cause: `dev/audit/rca/r11-carries-open/overlay/postmerge.py` copied `postmerge.py`'s `DISPOSED` pattern as a second written grammar, and `tools/policy/agreement.mjs` reads `dev/audit/rca/` as `tools/audit/rca/` (a legacy-layout alias), so the copy counted as an unregistered duplicate. Repaired at the head: `make_overlay.py` writes the pattern into a variable (`DISPOSED_SRC`) that `re.compile` receives, which the grammar finder does not read. `node tools/policy/agreement.mjs` at the head reports `unregistered=0`. Cheaper detector: that same run before the handoff; its standing cost is the 1.8 s the lane already takes, and `prepr.sh` runs it. Carry: dismissed: repaired in this pull request.
- `governance / instrument-self-tests` (job 141387528435, head `ba4b9a0cda`): step "Show the CI predictor", `ci_predict self-test: 5 failed`, each the same `AGREEMENT UNREGISTERED` line as above, planted into the self-test's fixture trees. Same cause and repair as `governance / wave-script`.
- `tests / nightly-status` (job 141387528468): `nightly-ha (2025.2.0)`, `nightly-ha (stable)` and `slow` failed in run 46208530028. It is not a required context on `main-protect`, and the lanes it reads run on `main`, not on this diff, which changes no code those lanes run. The cause is outside this group; owner the nightly lanes.
- `tests / fast (3.14, 1/4)`: red only on `main` merge commits of other pull requests (`b0a4ae22de`, #3883; `fa284cd457`, #3943; `a59a1b0d9a`, #3940; `tests/entities.py` shard), none on this group's own commits. Its answer is those pull requests'; the cause is outside this group.
- `code-scanning alert 69 (py/redos)`: `tests/replay.py` line 989 on `main` at `e041ac248e`, a file this pull request does not touch. Cause outside this group; owner the pull request that added that pattern.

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

