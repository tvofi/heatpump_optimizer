CLOUD DESIGN REVIEWER seat for tvofi/heatpump_optimizer, topic r11-churn-guard, at head 3f27f27d600a4427b574d282377658979ecb700f. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit, pull-request body or comment you produce; check your commits with `git log --format=%B` before pushing. Seat key: group=R11-CHURN-GUARD role=design-reviewer dimension=- model=claude-opus-5-5 seat=design-reviewer-r11-churn-guard
Setup: `git fetch --unshallow --tags origin`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`, and on REFUSE stop by your role's stop channel, stated below, holding its line, and start no work. Heavy work may still run in the background, with Monitor and no timeout. Never wait in one tool call longer than 240 s; poll again instead. Read your policy once, verbatim: `python3 -I tools/policy/role_pack.py render design-review --out $HOME/role-pack.md`, then that file in place of your role contract and INSTRUMENTS.md; on REFUSE read those files as before.
Role: read dev/governance/roles/design-review.md from main, and follow it exactly. Review the design at refs/heads/design/r11-churn-guard, SHA f47e3a54ccb5fc057f1b608120266bb782dccf23: `git fetch origin f47e3a54ccb5fc057f1b608120266bb782dccf23` and open a detached worktree there. The base the note names is judged against 3f27f27d600a4427b574d282377658979ecb700f. Rerun nothing; there is no code.
Output: write verdict.md, whose first line is exactly `Design review: approve f47e3a54ccb5fc057f1b608120266bb782dccf23` or `Design review: revise f47e3a54ccb5fc057f1b608120266bb782dccf23 <class>` (the class is lower-case letters and dashes), and run `bash tools/audit/seat/bus.sh push-design-verdict r11-churn-guard <verdict.md>`, which pushes refs/heads/design-verdict/r11-churn-guard and refuses a design that has moved; that push is the return signal. You may push only to that ref. Write no design, open no pull request and push no code. Your stop channel: a stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) pushes, by the same push-design-verdict command, a verdict.md whose first line is `Design review: revise f47e3a54ccb5fc057f1b608120266bb782dccf23 seat-refused`, then the refusing line, the command and its last lines; it is not a round. This is round 2: the previous verdict is at design-verdict/r11-churn-guard, commit f23d04d07c81ee1d13c0c4c1c7062eb25b6f64d7, first line `Design review: revise 05759c664b08aecc15ad83932b19dea54a181708 architecture-unsound` (`git show f23d04d07c81ee1d13c0c4c1c7062eb25b6f64d7:verdict.md`). Review what changed: `git diff 05759c664b08aecc15ad83932b19dea54a181708..f47e3a54ccb5fc057f1b608120266bb782dccf23`.
Never write to any branch except your return refs. Never work around a hook or a refusal; stop by your role's stop channel.
Discovery reads (search, list, read across files) go through Agent subagents, as the frugal routing guard requires: when it refuses inline work, dispatch a haiku or sonnet Agent subagent to do it rather than bypassing the guard; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json.

Brief (snapshotted when this payload was rendered):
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
