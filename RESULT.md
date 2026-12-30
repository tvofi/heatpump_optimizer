COMPLETE

# fix-r13-ha-deps

- PR 1, `handoff-wip/r13-ha-deps-pr1`: `bcf4edc21f71b8455b3769f7038d8eddad33936c`
- PR 2, `handoff-wip/r13-ha-deps-pr2`: `d1e272d0477df0809bd6b8be008d573ffe732f5b` (contains PR 1)

Base is the branches' own, `55c2b7f008`; main was not merged in. No pull request, no dispatch, no secret read, `HA_TYPING_AUTOMERGE` untouched. The review read is `7c412f1031`, compared with its final `1ed50e6f29`: the same findings.

## Findings

"Before" is the new tests run against the original PR 2 code (PR 1's tests against `2814d874`). "After" is green at the heads above.

| finding | commit | failing before | passing after |
|---|---|---|---|
| F1 armed and left | `dd0c1d1f0f` | publish-step check: arms auto-merge, no `land`; an armed pull request with the switch off answers `already-open`. The `land` cases fail on old code only because `land` did not exist | nothing is armed; approve, then merge by API with the sha only with `gate` green there; any refusal or the switch off dismisses; 14 `land` cases and 7 `gate` cases |
| F2 seat commit overwritten | `dd0c1d1f0f`, `d1e272d047` | publish step pushes over a seat's commit | `verify-branch`: at most one commit ahead, by the App, the lock alone |
| F3 no reviewer | `dd0c1d1f0f` | `bus.sh` exempts with no approval, a dismissed one, an older head's, another user's (`[0,0,0,0,0]`) | exempt only with the approver App's approval standing at the head (`[0,1,1,1,1]`) |
| F4 vacuous tests | `dd0c1d1f0f` | the review: 15 of 17 deletions survive | one refused case per condition, by text; table below, 0 of 80 survive |
| N1 failed step goes on | `dd0c1d1f0f`, `d1e272d047` | see below: under the runner's shell only an empty action pushed | each step dies on failure; unknown action refused |
| N2 not read from the head | `dd0c1d1f0f` | no `--head`, no comparison with the checked lock | both are conditions |
| N3 switch read two ways | `dd0c1d1f0f` | `'ON'` gives no refusal | exactly `on` |
| N4 pins below or removed | `dd0c1d1f0f` | a removed pin and a pin below the requirement give rc 0, no refusal | both listed in the report and refused; unread is refused |
| N5 main moves before the push | `dd0c1d1f0f` | publish step pushes over a moved lock | hash compared again after the reset |
| P1 two sentences | `65fe22c47a` | text, no test | first limited to classes 2 and 3; second "at the head the conditions were read at" |
| P2 window restarts | `bcf4edc21f` | `superseded` case gives `grace` | age of the oldest newer stable release |
| P3 untimed passes quietly | `bcf4edc21f` | untimed case gives `grace` and `::notice::` | `::warning::`, exit 0 |

N1: GitHub runs a `run:` step under `bash -e`, so the review's "refused push ends 0" (run without `-e`) does not happen on a runner. The explicit stops and the `case` are added anyway; this note has little red-before evidence.

## Runs

- `tests/entities.py` at `d1e272d047`: rc 1, last line `2 of 3509 ENTITY CHECKS FAILED`. At the untouched base `55c2b7f008`: rc 1, `2 of 3495 ENTITY CHECKS FAILED`, the same two (`zone_rows.py` neither skipped nor run; the `RUN_PART=fast` check). The review's trial merge with main passed all, so main has fixed both; not re-run here.
- `tests/typing_ruler.py`: rc 0, `ALL 12 typing-ruler source checks PASSED`; `--stable-ha 2026.12.4 --grace-hours 72` rc 0.
- `tools/ci/ha_typing_bump.py`: has no `--self-test`.
- `tools/policy/policy_lint.mjs`: rc 0, 0 errors. `rules_sync.mjs --check` and `dependabot_merge.py --self-test`: rc 0 (at `dd0c1d1f0f`).
- `tests/structure.py`: rc 0, `STRUCTURE RATCHET PASSED`, every metric at its budget. The job named "three budgets"; which three was not clear to me. The worst-case ones it prints first: `max_method_loc 333 <= 333`, `max_cc 44 <= 44`, `max_class_loc 5527 <= 5527`.

## For the second reviewer

- A merge now needs a later scheduled run (02:17 or 14:17 UTC), after `gate` is green. No `workflow_run` trigger was added.
- The publish job gained `checks: read` and reads `gate` with `github.token`. Whether the `hpo-author` App may merge by API was not tried: the workflow has not run.
- The approval stays on the pull request between runs. The ruleset does not dismiss it on a push, so a person could merge on it before the next run dismisses it. A run that fails before `land` dismisses nothing.
- If PyPI adds a file to a pinned release, the compiled lock's hashes differ from the head's: refused and dismissed, and a seat takes it.
- Not run: the workflow itself, the scoped gate, `prepr.sh` (no pull request). No red history was read.
- Comms: the `seat_comms.sh` loop exited three times with `lock stuck`; `wait_for.sh` carried the heartbeat after that.

## F4: each condition deleted in turn

Each row is one deletion or weakening in `tools/ci/ha_typing_bump.py`; the HA section of `tests/entities.py` without its pull-request-body check is run against it. Unchanged copy: passes.

```
red | postprocess_lock: problems.extend(lock_hash_problems(new_lock))
red | postprocess_lock: problems.append(f"lock header names pinned package(s) as `name==`: {ex
red | postprocess_lock: problems.extend(f"budget disagreement: {d}" for d in disagree)
red | postprocess_lock: problems.append(f"stable pin check not ok ({st}): {why}")
red | verify_bundle: problems.extend(lock_hash_problems(new_lock))
red | verify_bundle: problems.append(f"stale-hash comment spelling(s): {exposed}")
red | verify_bundle: problems.extend(f"budget disagreement: {d}" for d in disagree)
red | verify_bundle: problems.append(f"stable pin not ok ({st}): {why}")
red | verify_bundle: problems.append("no package versions changed between old and new lock"
red | verify_bundle: problems.append("lockfile header changed")
red | verify_bundle: problems.append(str(exc))
red | automerge_refusals: why.append( f"author is {user.get('login')!r} (id {user.get('id')}), n
red | automerge_refusals: why.append(f"not {STANDING} -> main within {repo}")
red | automerge_refusals: why.append(f"state is {pr.get('state')!r}, not 'open'")
red | automerge_refusals: why.append(f"draft is {pr.get('draft')!r}, must be False")
red | automerge_refusals: why.append("conflicts with main")
red | automerge_refusals: why.append( f"diff is not {LOCK_REL} alone modified in place: " f"{[(f
red | verify_automerge: why.extend(automerge_refusals(pr, files, repo))
red | verify_automerge: why.extend(lock_hash_problems(new_lock))
red | verify_automerge: why.append("commit list is empty")
red | verify_automerge: why.append(f"the pull request head {head_sha[:12]} is not the head who
red | verify_automerge: why.append("the lock at the head differs from the lock mypy checked")
red | verify_automerge: why.append(f"stale-hash comment spelling(s): {exposed}")
red | verify_automerge: why.append(f"new sdist-only package(s) require manual review: {new_sdi
red | verify_automerge: why.append(f"pin(s) removed from the lock: {removed!r}")
red | verify_automerge: why.append(f"pin(s) below the target's own requirement (None: unread):
red | verify_automerge: why.extend(f"typing budget disagreement: {d}" for d in disagree)
red | verify_automerge: why.append(f"stable pin not ok ({st}): {msg}")
red | verify_automerge: why.append(f"mypy exited {mypy_rc} (must be 0)")
red | verify_automerge: why.append("yanked package detected on PyPI")
red | verify_automerge: why.append("release-age cooldown not yet satisfied")
red | verify_automerge: why.append(f"HA_TYPING_AUTOMERGE is {automerge_var!r}, not 'on'")
red | verify_automerge: why.append("not every PR commit matches the verified head SHA")
red | verify_automerge: why.append(f"CODEOWNERS check failed: {exc}")
red | verify_automerge: why.append(f"{LOCK_REL} is code-owned: {owned_paths}")
red | verify_automerge: why.append("lockfile header is not byte-identical")
red | verify_automerge: why.append(f"lockfile split failed: {exc}")
red | branch_refusals: why.append(f"commit author is {author}, not the App")
red | branch_refusals: why.append(f"committer is {committer}, not the App")
red | branch_refusals: why.append(f"the commit does not touch the lock alone: {changed}")
red | lock_hash_problems: empty lock
red | automerge_refusals: payload not an object
red | author: login
red | author: type
red | author: id
red | ref: head ref
red | ref: base ref
red | ref: head repo
red | ref: base repo
red | verify_automerge: head is a dict guard
red | cooldown: HA fallback 24h -> 8h
red | cooldown: triple origin 6h -> 1h
red | cooldown: transitive 72h -> 1h
red | cooldown: untimed release
red | cooldown: age
red | cooldown: yanked
red | cooldown: docker tag agrees
red | yanked: rc
red | gate_green: name
red | gate_green: sha
red | gate_green: app
red | gate_green: newest
red | gate_green: status
red | gate_green: none
red | land: refusal
red | land: dismiss
red | land: no approver
red | land: approve once
red | land: approval code
red | land: dismiss code
red | land: gate
red | land: pinned sha
red | land: unread
red | standing: state
red | standing: who
red | standing: head
red | switch: exact on
red | below: marker
red | below: unread
red | branch: nothing ahead
```
