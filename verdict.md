Fix review: blocked b5bc7cb2fd69127e6143941a6455c8f58ff97e3f regression: roster_edit.py judges over a tracking ref whose branch the remote no longer has, so it publishes what bab690e1 refused
pending-ci: gate

Round 3, delta (bab690e1..b5bc7cb2), of PR #4899 (R12-OWNER-HOME-PATH). Body judged at 81c130b814dfed01c726982dcd4763b4bc2d38b5; it names this head. The previous block (48cb408f) and its notes are resolved. The repair, carried to the other appending pushers, opens one new fault in one of them. The harness is round 2's, unchanged, plus one arm and a mutant list the reviewer built; all on local bare repositories with made-up lines.

## Blocking

1. **A deleted roster branch's old content goes out again.** `write_roster` (tools/audit/seat/roster_edit.py:1429) now calls `content_guard.pushed(..., [base_sha])`. `base_sha` is not what origin answered: `prepare_worktree` reads the local tracking ref `origin/<branch>`, and `fetch_target` goes on past "couldn't find remote ref" without dropping that ref. When the branch was deleted on origin and this clone still tracks it, the new commit is built on the old tip, the old tip vouches for itself, and the push creates the branch again with everything it held.
   Measured through the head's own `fetch_target` and `write_roster`, only the lint, the triage gate and the roster lookup stubbed (ev/roster_stale.py, ev/roster_stale.head.out, ev/roster_stale.base.out). An address in the deleted branch: refused at bab690e1, sent at this head, and on origin afterwards. With the pre-push hook installed it is still sent, because the hook does not read the strict classes; a host path is stopped by the hook, and only by it. Null: over a live branch that holds the address, the clean edit is sent, as intended.
   Deleting a branch to take a line back is the case this pull request exists for, and the body says "A tracking ref whose branch is gone or was rebuilt vouches for nothing". It is round 1's item 3 on another path. The other four appending pushers take the tip from what the remote answers: `bus.sh`, `body_push.sh` and `cloud_dispatch.py` by reading, `state_docs.py` measured.
   Repair: when the remote has no such branch, drop the stale tracking ref (or do not use it as the base), so the edit starts at `origin/<ref>`. Measured as a sketch: the edit is sent and the address stays off origin. `roster_sync.py` swallows the same missing-ref error before the same `write_roster`, so put the repair where both pass, such as `prepare_worktree`. Add the arm to the self-test.
   Carry: R12-OWNER-HOME-PATH

## The previous block

- The bus wedge: resolved. A clean round is sent over a round that holds a scratch root or an address; a round that adds an address is refused (ev/bus_wedge.head.out, against ev/bus_wedge.base.out). Both arms are in the bus self-test.
- Note mutation (main's older tip): resolved, the mutant is killed.
- Note false-stand (origin_scan.py, probe R1): resolved, clean at this head and named at the base. Leaks a moved ref still publishes are still named (S1, S2).
- Note undocumented-gap: resolved, and narrowed: an old checkout is judged by main's copy of the guard.
- The rest of the probe reads the same at both ends.

## The class

The append rule was checked against every tracked push site. `bus.sh` (one production push, four callers), `body_push.sh` (two), `state_docs.py`, `roster_edit.py` and `cloud_dispatch.py` append and are judged over the tip. `app_push.sh`, with its callers that add a merge to a pull request's branch, stays judged over main; the body states it, and it is right, since `--check` refuses the same commits. No unnamed wedge was found.

## Notes

- Note: branch-behind: the pull request's branch is at dfa75e93, a merge of bab690e1 that this handoff does not hold; the two merge without a conflict.
   Carry: dismissed: the update path merges it

## Confirmed

- Mutants: 16 of 16 of the reviewer's mutants of the delta are killed (ev/mutants.out), among them "the new commit vouches for itself" in the four appending pushers this delta changes. The unedited clone passes the state and roster self-tests.
- `bus.sh --self-test` on Linux, run here: 275 checks, 0 failed, rc 0. The other self-tests of the changed files and `ref_privacy.py --check` (0 refused): ev/selftests.out. `session-start.sh --self-test`: rc 0, and it leaves no hook in the clone (ev/hook_arm.head.out).
- The delta touches no version, notes, claim, golden, budget or closure file. The head merges into main 957fc661 without a conflict.

## Not done

- The cloud test ciproxy-4899-b5bc7cb2 had published no result when this was written; a merge verdict would need it. The gate and the mutation table were not run (CI's), nor the macOS lane.

RESULT blocked: 1 blocking item, 1 note; the previous block and its 3 open notes resolved
