Fix review: merge 79aaf269bd7b399159685d30cec5c30af3a63508

bus-nonce: 5993999883b0fc6766f25d1c4ebc1e5c
pending-ci: gate

## Verdict

The head changes `tools/ci/selftest_closures.json` alone and adds exactly the 12 reads main's measured run 47054962174 reported as owed: `tools/audit/seat/unread.py` into the `files` set of 12 steps, each set kept sorted, nothing removed. It merges cleanly with origin/main.

## Evidence

- Head reviewed: 79aaf269bd7b399159685d30cec5c30af3a63508; parent 9efc23202f2172208c822244580df78b2944b06b (origin/main at review time); one commit; `git diff --name-only` lists the table alone (ev/HEAD.txt).
- Merge: `git merge-tree --write-tree origin/main 79aaf269bd7b` rc=0, tree 761d83067467 (ev/merge-tree.txt).
- Table diff, structural (ev/table-diff.txt): 12 changed paths, each `/steps/<id>/files +['tools/audit/seat/unread.py'] -[]`, sorted=True, for beat-job-rows, cloud-dispatcher, field-coverage, hooks-setup, merge-train, open-pr, outside-contract, owner-only-channel, pr-args, prepr, selftest-wiring, update-pr. No key or other value changes.
- Independent source of the claim: run 47054962174 is a push run on main at 0cb4942b935b (an ancestor of the parent; `unread.py` is present there, blob 71479d1d). Its job `governance / instrument-self-tests` (144077857678, success) log prints `selftest_scope check: 131 gated step(s), 0 refusal(s); ABSORB OWED: 12 read(s), 12 step(s)` and the same 12 step ids with `UNDER-SCOPED ... files misses ['tools/audit/seat/unread.py']` (ev/ci-job-144077857678-drift-lines.txt). The PR's 12 additions match that list one for one.
- At the head: `selftest_scope.py static` -> 131 gated step(s), 0 problem(s), rc 0; `selftest_scope.py grows --old <parent table> --new <head table>` -> 0 reads dropped, rc 0 (ev/static-grows-head.txt).
- Mutant / control: `grows` with the tables reversed (the head's 12 reads dropped) -> rc 1, `12 read(s) of the old table the new one drops`, naming every step (ev/mutant-grows-tail.txt). The check moves under the perturbation. The PR carries no code to mutate (body: n/a, generated data only), which the diff confirms.
- The body's one figure, `selftest_absorb.py verify --head 79aaf269bd7b`, could not be re-derived in this session: it printed `SELFTEST-ABSORB VERIFY-REFUSED regeneration at 9efc23202f21 absorbs nothing: SELFTEST-ABSORB UNREADABLE no selftest-closures artifact in run(s) 47054962174` (ev/verify.txt). Root: the artifact exists (id 15699903258, not expired, 60895 bytes), but its download redirects to a blob-storage host that this session's agent proxy refuses (403). That is the session's network, not the head. The structural diff plus the CI log above checks the same claim by another path; byte-identity of a regeneration was not checked.
- CI: `merge_train.py classify 79aaf269bd7b... --pr 4046` polled 10:07-10:39 UTC, last line `WAIT 79aaf269bd7b399159685d30cec5c30af3a63508 pending: gate red: none` (rc 3) (ev/classify.txt). No red at this head, so no `## Red checks` answer is owed. The relay posts this verdict once `gate` is green at this head.

## Findings

- `selftest_absorb.py verify` reports an unreadable regeneration (inner `beat` rc 2, UNREADABLE) as `VERIFY-REFUSED` with rc 1 (tools/audit/seat/selftest_absorb.py, `if rc != 1: return 1, ...` in `verify`). A reader keyed on the word or the rc would treat an artifact it could not fetch as a refusal of the head. This is in main, outside this PR's diff. Carry: dismissed: pre-existing in main and outside this PR's diff (data-only); recorded for the orchestrator to route, not settled here
- `review_packet.py`'s `unread_state()` (tools/audit/seat/review_packet.py:295 at main) joins `git rev-parse --path-format=absolute --git-common-dir` stdout without stripping its newline. Rendering the packet therefore wrote `hpo-unread.json` to an untracked `<repo>/.git\n/` directory in the working tree, not to the git directory (ev/stray-unread-state.txt). The unread tally never persists where its docstring says, and the stray directory makes Stop hooks ask a seat to commit it. One-word fix: `.strip()`. In main, outside this PR's diff. Carry: dismissed: pre-existing in main and outside this PR's diff; recorded for the orchestrator to route, not settled here

## Friction

- The artifact download host is blocked by the cloud seat's agent proxy, so no cloud reviewer can run the standing absorb PR's named regeneration figure. A cloud reviewer needs another route to verify these PRs (the CI log was used here).
