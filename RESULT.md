Ready: 8c190ab5aec59ad13674b3d3d83733f7ac3bcf86

Head pushed to `handoff-wip/r13-ha-deps-pr2-open`. No pull request opened; the repository variable is untouched.
Reviewed head: `fb51262cbed2f7413317d38fb6cb98457ffbe910`. First change: `handoff-wip/r13-ha-deps-pr1` (`b1b9164b92`, already in the reviewed head; no `-open` ref existed). It is not in `main` yet. `main` joined: `718a1296a7`.

## Differences from the reviewed head beyond main's and the first change's files
Commit `a4435a998e` alone:
- `tools/ci/ha_typing_bump.py`: `TRIPLE_ORIGIN_HOURS` 6.0 to 24.0.
- `tests/entities.py`: the self-test rows move to 23 h (refused) and 25 h (accepted), with and without an agreeing image; `_HA_5H` is now `_HA_AGREED_23`; two check names no longer say 6h or 5h.
- `dev/governance/decisions/0011-app-authored-identity.md`: one sentence names `HA_TYPING_AUTOMERGE` and that merging is off unless it is exactly `on`.
The merges of `main` had no conflict; in the three files both sides had changed (CODEOWNERS, closures.json, entities.py) every added line of both sides is present.

## Said, not changed
The 24 h fallback (`FALLBACK_HA_HOURS`) now equals the first limit, so `triple_origin` changes no result. Left in place: removing it is not only a deletion (the constant that stays would need a rename, and `--docker-ver`, the GitHub release read and their tests would go).
No other text stated 6 h apart from one self-test name.

## Checks
- At `a4435a998e`: `tests/entities.py` rc 0, 3523 checks; `policy_lint.mjs --budgets`, `structure.py`, `rules_sync.mjs --check`, `typing_ruler.py` rc 0; `closure.py no-copies` rc 0.
- `closure.py check --partial` had no fresh recordings to check against: it judged nothing.
- Mutant (6 h): the HA section of `entities.py`, run by itself, has 1 red check; 0 red at the head.
- At `8c190ab5aec59ad13674b3d3d83733f7ac3bcf86`: `prepr.sh` scoped rc 0, code steps skipped. `entities.py` was not rerun here; the merge after `a4435a998e` changed two roster files only.
- A first `prepr.sh` run predicted a wave-script red because this clone had no tags; with tags fetched it did not.
- The red history was not read here.

## For the orchestrator
`## Approval` is in BODY.md and says the owner's approving review is pending: the diff against `main` touches policy files. The trial run steps in BODY.md were read from the workflow, not run.
