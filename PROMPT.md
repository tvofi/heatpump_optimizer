CLOUD DESIGNER seat for tvofi/heatpump_optimizer, topic r11-churn-guard, at head 004f30d3f57ac9e9c82076b3eeba6d30821c2e62. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit, pull-request body or comment you produce; check your commits with `git log --format=%B` before pushing. Seat key: group=- role=designer dimension=- model=claude-opus-5-5 seat=designer-r11-churn-guard
Setup: `git fetch --unshallow --tags origin`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`, and on REFUSE stop by your role's stop channel, stated below, holding its line, and start no work. Heavy work may still run in the background, with Monitor and no timeout. Never wait in one tool call longer than 240 s; poll again instead. Read your policy once, verbatim: `python3 -I tools/policy/role_pack.py render designer --out $HOME/role-pack.md`, then that file in place of your role contract and INSTRUMENTS.md; on REFUSE read those files as before.
Role: read dev/governance/roles/designer.md from main, and follow it exactly. The base is 004f30d3f57ac9e9c82076b3eeba6d30821c2e62 (`git fetch origin 004f30d3f57ac9e9c82076b3eeba6d30821c2e62`); name it in the note. Write no production code.
Output: write the note as design.md in a directory of your own and run `bash tools/audit/seat/bus.sh push-design r11-churn-guard <design.md>`, which pushes refs/heads/design/r11-churn-guard; that push is the return signal, and the design/r11-churn-guard tip is the SHA you hand off. You may push only to that ref. Open no pull request, push no handoff ref and write no delivery row. Your stop channel: a stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) pushes, by the same push-design command, a design.md whose first line is `Design blocked: <the refusing line>`, then the refusing command and its last lines; the dispatcher refuses a design reviewer over it.
Never write to any branch except your return refs. Never work around a hook or a refusal; stop by your role's stop channel.
Discovery reads (search, list, read across files) go through Agent subagents, as the frugal routing guard requires: when it refuses inline work, dispatch a haiku or sonnet Agent subagent to do it rather than bypassing the guard; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json.

Brief (snapshotted when this payload was rendered):
CONTINUATION (re-cut) of R11-CHURN-GUARD after design review REVISE NUMBER 1 of at most 3 (design-review.md: a third revise sends the designer to re-cut from scratch): `Design review: revise 05759c664b08aecc15ad83932b19dea54a181708 architecture-unsound` (design-verdict/r11-churn-guard f23d04d07c81ee1d13c0c4c1c7062eb25b6f64d7, 2026-12-05 22:25Z). Do not restart: resume from design/r11-churn-guard at 05759c664b08aecc15ad83932b19dea54a181708 (`git fetch origin 05759c664b08aecc15ad83932b19dea54a181708 && git show 05759c664b08aecc15ad83932b19dea54a181708:design.md`) and read the full verdict (`git fetch origin f23d04d07c81ee1d13c0c4c1c7062eb25b6f64d7 && git show f23d04d07c81ee1d13c0c4c1c7062eb25b6f64d7:verdict.md`). Push the revised design.md to the same ref with the same push-design command. The next design review is a delta review from 05759c66 to your new tip: keep the sections the verdict found sound stable, and list at the top of the note each change against the revise point.

Answer the revise point. It is carried verbatim from the verdict:

## Revise point (1)

1. design.md section 3, row `merge_train.py add <n> <verdict40> --front`: the automatic action's precondition is not sound, so it fails brief item 4. architecture-unsound.
   - Today the train has one autonomous writer, `merge_train.py sweep`. It adds nothing while the obligations ledger holds an open `train-stop` (merge_train.py:5586-5602, `SWEEP HELD`, pinned at :8377-8386). The guard would be a second autonomous writer with no such check.
   - The guard's precondition is "merge verdict at the live head and `already_held` false". But bus.sh's post already adds every merge verdict (`add --auto`, instruments/merge_train.py.md:51-53). So the precondition is true mainly when that add did not happen, and the main case is a train the orchestrator stopped.
   - In that case `add` with no live train *starts* one, over every ready pull request (merge_train.py:2021-2034, carry 14; instruments/train.sh.md:26-29). The guard would restart a stopped train and merge more than the one CP PR.
   - Fix wanted: the action's precondition also requires no open `train-stop`, using the sweep's ledger read (shared, not copied). It should also require a live train, or take `--only` so it never starts a train over the ready set. When a precondition fails, it stays an owed line on the board (for example a `front-owed` tail). Add both preconditions to section 7's self-test and mutation targets: a stop is open → no add; no live train → no train started.
   - Also settle the entry point. The brief names `train.sh add --front`; the note calls `merge_train.py add` directly. Say which one, and which flags start the train (train.sh's `RECOMMENDED`) if it ever does.

Fold the verdict's notes for the fixer into the design, so the fixer inherits them as design. Verbatim:

## Notes for the fixer

- `beat_jobs.event` dedupes over the whole history (beat_jobs.py:339-345). A second `CHURN-CLEAR #<n> <head8>` at the same head is dropped from `events.txt`, and so is a re-flag whose key equals an earlier one. Only the level file carries it. Pin which stream owns re-emission, or make each line unique (for example a flag epoch). Carry: R11-CHURN-GUARD (item n1)
- An unreadable `merge_train.py owed-reds` (rc 2, no ruleset) must make the whole pass `churn: UNREADABLE`. RR must never silently become 0. Add a case to the UNREADABLE self-test. Carry: R11-CHURN-GUARD (item n2)
- `owed_unactioned.py` is on `INERT_EXCEPT` (tests/closure.py:651), so it is in the recorded closure. Its new churn self-test cases must stay inline: opening `fixtures/churn_3907/` or `churn_guard.py` from there makes it UNDER-SCOPED. Carry: R11-CHURN-GUARD (item n3)
- The ci_priority `tier()` and `dispatch_rank` predicates differ in one case: a group id in the critical set that the roster does not hold is `RANK_TOP` but `instrument` (ci_priority.py:119-121; roster_lib.py:1198). Put that case in the agreement self-test fixture, or state the difference on the instrument page. Carry: R11-CHURN-GUARD (item n4)
- H72 counts first-parent commits that survive on the live head, so a force-push that rewrites history lowers the count. Name this limit on the instrument page next to the activity-API calibration. Carry: R11-CHURN-GUARD (item n5)
- The note cites cp_owed's UNREADABLE branch as beat_jobs.py:668-670; at the base it is :669-671. Re-anchor every `path:line` at your own merge base. Carry: R11-CHURN-GUARD (item n6)
- The round note's `vacuous_probe.py` applies at the fixer's handoff. There is no code at this SHA to probe. Carry: R11-CHURN-GUARD (item n7)

Seat token count: not reported by the harness.

Routed decision, open: the verdict routes "decision: orchestrator" on the roster `files` for R11-CHURN-GUARD (gain owed_unactioned.py, governance.yml, selftest_closures.json; lose cloud_relay.sh, tests/closure.py; design.md section 8). The ruling is pending with the orchestrator. Do not edit the roster (designers never do). Keep section 8 as the proposed file set, and make no other part of the design depend on the outcome.

The original brief, unchanged, follows.

Owner order, freeze-exempt (tvofi, 2026-12-05, to the orchestrator in chat: "if the local overlay works well, i want it built and exempt from the instrument freeze"; seat-ledger DECISION 2026-12-05T19:57:03Z). The churn-guard overlay passed three clean wake passes (19:55:41Z, 20:11:18Z and 20:27:21Z: three lines on the first pass, then no duplicates and no new flags) on the 14 PRs open at 19:55Z. That is the works-well evidence, from the RCA of the #3907 cycle (root-cause seat, 2026-12-05; P-R11-CHURN-GUARD in the round proposals). Build it this round as a tracked instrument. Size L: the designer goes first (decision 0014), then design review, then the fixer on Design review: approve.

WHY (process state (a), defect-root-cause.md): no instrument counts repetitions. owed_watch.py's cp-owed arm fires once per step past its grace, so #3907 drew 72 CP-OWED acks that each read "in flight". Over the same span three merge verdicts were lost to head moves (909299b6, 7144d788 never posted, 8d25d2c5), and the PR made 49 first-parent head moves in 9.6 days. Re-measure every figure at your own base; never carry these.

BUILD:
(1) A churn-guard instrument in tools/audit/seat/ that reads every open PR, plus a page under tools/audit/seat/instruments/ and a row in INSTRUMENTS.md. It needs a hermetic --self-test, and the instrument self-test lane runs it.

(2) Keep the calibrated rules and thresholds. Any change is a design decision, re-calibrated on the live open PRs with its null set named.
- B72: 3 or more blocked verdicts in 72 h.
- B24: 2 or more blocked verdicts of ONE class in 24 h.
- H72: 15 or more pushes in 72 h (one push is the commits within a short gap).
- RR: 3 or more main-merge pushes in 72 h whose required test or governance job failed, or that a blocked verdict names. The pin-autofix mutation job and the edit-kind gate are excluded.
- LV: a merge verdict that is not the live head and is at least 6 h old.
Nothing older than the PR counts. The thresholds the owner first suggested (6 moves, 2 blocks in 24 h, 2 remerge-reds) flagged three normal review days, which became the null set.
The impact score stays: score = 30 x CP floor (gate_priority.py rank of at least 1, or the group on the plan's critical path) + 10 x critical-path after-dependents + 3 x other after-dependents + 2 x held, where held is the open PRs that share a hand-resolved hot file with it. A file a merge driver resolves holds nobody. Closeout groups count as plain dependents. Lines are printed highest score first. Each line names a cause class: MAIN-ABSORB, AUTOFIX-RACE, REVIEW-BLOCK or HEAD-CHURN.
The tracked build reads no host path. The plan, the critical path and the after-edges come from the round roster and the tracked plan source. The overlay read a host plan file and the cp-hot-hold overlay's constant; neither is acceptable in the tracked build.

(3) Board wiring. A beat row in beat_jobs.py and beatd.jobs.json replaces the overlay's 15-minute loop and writes CHURN, CHURN-CP and CHURN-CLEAR lines to the wake's event stream, which owed_unactioned.py reads. Each line is owed a DISPOSED CHURN disposition. A flagged PR is emitted again only when its counts or head change, or on a reminder interval. An unreadable pass prints one UNREADABLE line, never partial lines, the way the cp-owed row does.

(4) Turn alerts into actions automatically where that is sound. The design states, per action, the precondition, idempotence, how it lifts, and the record it leaves. In scope are only the entry points that already exist:
- For CHURN-CP with a merge verdict at the live head that the train does not hold: train.sh add --front (merge_train.py add --front).
- The absorb hold: put the CP PR in the relay's existing handoff hold (cloud_relay.sh HOLD), and lift it when the PR merges or drops below every threshold. The relay's documented writer rule (orchestrator only) must then name the guard. The design settles that change, or keeps the guard to emitting the hold as an owed line.
- ci_priority.py's cp-hotfix tier: confirm it reads the PR, never duplicate it.
An action the design cannot make sound stays an owed line on the board.

(5) Null control: a non-looping PR is never flagged. The self-test covers blocks of different classes, 14 pushes, 2 remerge-reds, a young merge verdict and a driver-merged shared file. Perturbations: the same merges with a green gate flag nothing. The fixer also shows the detector live, per defect-root-cause.md. Replayed on #3907's recorded history (its verdict ref and first-parent commits, frozen as a fixture at a named time), it fires CHURN-CP with LV and RR. On a clean PR the design names and measures, it is silent. The live open-PR scan before and after must reproduce the calibration's flagged and unflagged sets, or name why each one differs.

(6) Classify every new tracked file, closure or INERT (tests/closure.py), and pay any structure budget by improving code.

NOT IN THIS GROUP: the RCA's MISSING and PARTIAL pieces that sit on other seams go to their own destinations (finding-propagation.md).
- CP-first ordering in the reviewer dispatch queue (bus.sh): per the owner's 2026-12-05 amend ("CP-first machinery should already exist; gaps get local overlay + proposal as usual (not a mid-round build)"), it is a local overlay plus the round-end instrument triage. The guard only exposes the flagged-CP set for such a reader.
- The per-path train hold behind a CP entry and the TIMEOUT skip (merge_train.py): P-R11-CP-HOT-FILE-HOLD.
- The merge driver for tests/features_frozen_budgets.json: P-R11-HOT-REGEN.
- The out-of-range tests/case_closures.json table: R11-HOTFIX-CASE-CLOSURES.
- The early reviewer mint: P-R11-CP-EARLY-MINT.
- The pubrev head-follow: P-R11-PUBREV-FOLLOW-HEAD.
- A merge-main bot hold for a CP PR (merge_main_bot.py): the round-end triage.

After: none
