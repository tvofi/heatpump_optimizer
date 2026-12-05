Design review: revise 05759c664b08aecc15ad83932b19dea54a181708 architecture-unsound

Design: refs/heads/design/r11-churn-guard at 05759c664b08aecc15ad83932b19dea54a181708, judged against base 004f30d3f57ac9e9c82076b3eeba6d30821c2e62 (detached worktree; nothing rerun, no code).

## Revise point (1)

1. design.md section 3, row `merge_train.py add <n> <verdict40> --front`: the automatic action's precondition is not sound, so it fails brief item 4. architecture-unsound.
   - Today the train has one autonomous writer, `merge_train.py sweep`. It adds nothing while the obligations ledger holds an open `train-stop` (merge_train.py:5586-5602, `SWEEP HELD`, pinned at :8377-8386). The guard would be a second autonomous writer with no such check.
   - The guard's precondition is "merge verdict at the live head and `already_held` false". But bus.sh's post already adds every merge verdict (`add --auto`, instruments/merge_train.py.md:51-53). So the precondition is true mainly when that add did not happen, and the main case is a train the orchestrator stopped.
   - In that case `add` with no live train *starts* one, over every ready pull request (merge_train.py:2021-2034, carry 14; instruments/train.sh.md:26-29). The guard would restart a stopped train and merge more than the one CP PR.
   - Fix wanted: the action's precondition also requires no open `train-stop`, using the sweep's ledger read (shared, not copied). It should also require a live train, or take `--only` so it never starts a train over the ready set. When a precondition fails, it stays an owed line on the board (for example a `front-owed` tail). Add both preconditions to section 7's self-test and mutation targets: a stop is open → no add; no live train → no train started.
   - Also settle the entry point. The brief names `train.sh add --front`; the note calls `merge_train.py add` directly. Say which one, and which flags start the train (train.sh's `RECOMMENDED`) if it ever does.

## Checked and found sound (no revise)

- Owning seam (step 1): `churn_guard.py` is the one owner. `merge_train.py`, `cloud_relay.sh` and `ci_priority.py` are only called or read.
- The note's correction to the brief holds:
  - `owed_unactioned.py` reads only `--tick` (FAMILY :56, `key_of` :79). Its ack grammar is `OWED-ACK` (:62).
  - Nothing in it reads `events.txt`.
  - beat_jobs `owed_check` (:383-396) is the caller that must pass `--churn`, and it is in the edited set.
- CP floor: `dispatch_rank <= RANK_TOP` is exactly `derived_priority >= 1` (gate_priority.py:135-137; roster_lib.py:1183-1198).
- Hold kept as an owed line: the writer rule is at cloud_relay.sh:114-115, and a held PR is skipped at :749-751. Both reasons check out against the tree.
- The watched set in `owed_watch.py` is CP plus outside only (:13-17).
- Self-test lane: the step id `gantt-and-verdict-audit` is in the `instrument-self-tests` job (governance.yml:1605-1615) and in `tools/ci/selftest_closures.json`.
- `merge=` drivers are read from `.gitattributes`. Roster `hot_files` are basenames, which matches the note's held rule.
- Sibling designs (step 5): I checked all 81 `design/*` refs against the roster at handoff/audit-r11-roster a3710761. No group outside `done` claims `beat_jobs.py`, `beatd.jobs.json`, `owed_unactioned.py`, `governance.yml` or `selftest_closures.json` as a live design.
  - R11-CARRY-BEAT-RECORD (`carries-open`) lists `beat_jobs.py` and `beatd.jobs.json`. It has no design ref in flight.
- D12: no `custom_components/**` or `www/**` path is reached, so no matrix is owed.
- Cost (step 6): about 11 edited or new files plus one fixture directory fits L.

## Decisions routed

- decision: orchestrator. Roster `files` for R11-CHURN-GUARD would gain `owed_unactioned.py`, `governance.yml` and `selftest_closures.json`, and lose `cloud_relay.sh` and `tests/closure.py` (design.md section 8). Open; it needs ruling before a fixer is dispatched.

## Notes for the fixer

- `beat_jobs.event` dedupes over the whole history (beat_jobs.py:339-345). A second `CHURN-CLEAR #<n> <head8>` at the same head is dropped from `events.txt`, and so is a re-flag whose key equals an earlier one. Only the level file carries it. Pin which stream owns re-emission, or make each line unique (for example a flag epoch). Carry: R11-CHURN-GUARD (item n1)
- An unreadable `merge_train.py owed-reds` (rc 2, no ruleset) must make the whole pass `churn: UNREADABLE`. RR must never silently become 0. Add a case to the UNREADABLE self-test. Carry: R11-CHURN-GUARD (item n2)
- `owed_unactioned.py` is on `INERT_EXCEPT` (tests/closure.py:651), so it is in the recorded closure. Its new churn self-test cases must stay inline: opening `fixtures/churn_3907/` or `churn_guard.py` from there makes it UNDER-SCOPED. Carry: R11-CHURN-GUARD (item n3)
- The ci_priority `tier()` and `dispatch_rank` predicates differ in one case: a group id in the critical set that the roster does not hold is `RANK_TOP` but `instrument` (ci_priority.py:119-121; roster_lib.py:1198). Put that case in the agreement self-test fixture, or state the difference on the instrument page. Carry: R11-CHURN-GUARD (item n4)
- H72 counts first-parent commits that survive on the live head, so a force-push that rewrites history lowers the count. Name this limit on the instrument page next to the activity-API calibration. Carry: R11-CHURN-GUARD (item n5)
- The note cites cp_owed's UNREADABLE branch as beat_jobs.py:668-670; at the base it is :669-671. Re-anchor every `path:line` at your own merge base. Carry: R11-CHURN-GUARD (item n6)
- The round note's `vacuous_probe.py` applies at the fixer's handoff. There is no code at this SHA to probe. Carry: R11-CHURN-GUARD (item n7)

Seat token count: not reported by the harness.
