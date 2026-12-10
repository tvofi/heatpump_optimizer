CLOUD DESIGN REVIEWER seat for tvofi/heatpump_optimizer, topic r11-plan-page-two-tab, at head 44bcd608243a2333aecde2f6be61460c67f2bc58. Never send push notifications. Seat key: group=R11-PLAN-PAGE-TWO-TAB role=design-reviewer dimension=- model=opus seat=design-reviewer-r11-plan-page-two-tab
Review the design at refs/heads/design/r11-plan-page-two-tab, SHA 99d74ea20b7fe480683f53689659d981946d606f: `git fetch origin 99d74ea20b7fe480683f53689659d981946d606f` and open a detached worktree there. The base the note names is judged against 44bcd608243a2333aecde2f6be61460c67f2bc58.
Output: write verdict.md, whose first line is exactly `Design review: approve 99d74ea20b7fe480683f53689659d981946d606f` or `Design review: revise 99d74ea20b7fe480683f53689659d981946d606f <class>` (the class is lower-case letters and dashes), and run `bash tools/audit/seat/bus.sh push-design-verdict r11-plan-page-two-tab <verdict.md>`, which pushes refs/heads/design-verdict/r11-plan-page-two-tab and refuses a design that has moved; that push is the return signal. You may push only to that ref. Write no design, open no pull request and push no code. Your stop channel: a stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) pushes, by the same push-design-verdict command, a verdict.md whose first line is `Design review: revise 99d74ea20b7fe480683f53689659d981946d606f seat-refused`, then the refusing line, the command and its last lines; it is not a round. This is round 2: the previous verdict is at design-verdict/r11-plan-page-two-tab, commit 1c6b91ed3e0046c75683b9e9bca4e7909098aa2e, first line `Design review: revise 4f93c5fbf6fb979565b32844a999dc8399d16891 class-open` (`git show 1c6b91ed3e0046c75683b9e9bca4e7909098aa2e:verdict.md`). Review what changed: `git diff 4f93c5fbf6fb979565b32844a999dc8399d16891..99d74ea20b7fe480683f53689659d981946d606f`.
Never write to any branch except your return refs.

Brief (snapshotted when this payload was rendered):
Design first: the permanent two-tab plan page built to the owner-ruled prototype of 2026-11-13 (next-round tab, preliminary Gantt, closure figure excluding next-round, running groups), and the gantt_drift accept expiry (a 44 h closure slip hidden by a never-expiring accept). Carried from R11-CARRY-BEAT-RECORD (carries 8 to 15, moved from the absorbed R11-CARRY-PLAN-PAGE).

After: none

Carry 0: Re-routed from R11-CARRY-BEAT-RECORD carry 8 by the orchestrator's CARRY-ONLY-OPEN audit routing, 2026-12-09 (it was dismissed or sat on closeout cleanup, which is for tidy-ups only). Re-measure at your merge base. Text verbatim:

Brief of R11-CARRY-PLAN-PAGE, absorbed into R11-CARRY-BEAT-RECORD by the round-11 carry-absorb roster seat (owner order tvofi 2026-12-03, verbatim: "absorb them into live groups"; the 2026-12-02 ruling that nothing is deferred to round 12); its acceptance terms (null control, done-when) bind the carries moved from it. Verbatim:

The round plan page in tools/audit/seat/plan_page.py, built to the two-tab the plan page's tab builder script prototype: next-round groups on a second tab with a preliminary Gantt, the round's closure figure excluding them, running groups not shown as not started, serial pricing, numbered-list descriptions rendered whole (one_line_brief cuts at the first period then space), the plan beat passing --live-refs/--in-flight with the local render-timeout raise retired, and gantt_drift.py's accept on CLOSURE lapsing after the slip it accepted. Null control: a fixture roster with one next-round group must change the closure figure only when the exclusion is reverted. Done when each carry is built with a self-test arm or dismissed with a number. Sources: R11-PRE-ACK-COMPLETION (PR #3635), R11-PRE-PLAN-RENDER (PR #3622). Every carry below is copied verbatim from its source group; re-measure each carried figure at your own merge base before building, and dismiss with the number any carry that no longer reproduces there. Created by the round-11 carry map (handoff-wip/r11-carry-map, the round-11 carry map).

Carry 1: Re-routed from R11-CARRY-BEAT-RECORD carry 9 by the orchestrator's CARRY-ONLY-OPEN audit routing, 2026-12-09 (it was dismissed or sat on closeout cleanup, which is for tidy-ups only). Re-measure at your merge base. Text verbatim:

Moved from R11-CARRY-PLAN-PAGE carry 0 (0-based at roster f82b88a784) by the round-11 carry-absorb roster seat (owner order tvofi 2026-12-03, verbatim: "absorb them into live groups"; the 2026-12-02 ruling that nothing is deferred to round 12). Text verbatim:

Moved from R10-TICK-RESIDUE-P3 carry 32 (0-based at roster f6ff22c373) by the round-10 round-end triage (triage: dev/programme/triage/r10-round-end.md#P751 at 2e17928032; ratified by tvofi 2026-11-15). Text verbatim:

R10-TICK-RESIDUE-P3 (triage: dev/programme/triage/s6-batch229.md#P695 at 45adb0c3b4), line numbers at 45adb0c3b4. tools/audit/seat/gantt_drift.py:20-22 and :95: an ack of kind "accept" on key CLOSURE silences the key and re-baselines it with no expiry, so the 2026-11-05T06:31Z accept (acks.txt line 104, one slip of about a day) re-baselined every later closure slip and printed only "GANTT-BASELINE re-baselined (accepted: CLOSURE ...)": on 2026-11-12 baseline 2026-11-14T14:51Z against live 2026-11-16T11:12Z, a 44 h slip never surfaced as CLOSURE. Change: an accept lapses after the one slip it accepted (record the accepted closure value with the ack, or an until=; a later forecast past it prints CLOSURE again). Failing test first in the self-test beside :200-205: an accept recorded at closure X, a forecast at X+1 h prints CLOSURE; null control: a forecast at or before X stays silent. Severity high. Carry: R10-TICK-RESIDUE-P3

Carry 2: Re-routed from R11-CARRY-BEAT-RECORD carry 10 by the orchestrator's CARRY-ONLY-OPEN audit routing, 2026-12-09 (it was dismissed or sat on closeout cleanup, which is for tidy-ups only). Re-measure at your merge base. Text verbatim:

Moved from R11-CARRY-PLAN-PAGE carry 1 (0-based at roster f82b88a784) by the round-11 carry-absorb roster seat (owner order tvofi 2026-12-03, verbatim: "absorb them into live groups"; the 2026-12-02 ruling that nothing is deferred to round 12). Text verbatim:

Owner instruction 2026-11-13 (tvofi, verbatim: "The plan html for round 10 should also not show the round 11 groups"): a round s plan page and its closure figure cover that round s groups only. Groups that belong to the next round (its pre-finder groups, its intake group, groups deferred to it) are neither drawn nor counted in closure; at most one line says how many are queued for the next round. Null control: a roster with a next-round group renders the same closure and the same lanes as the roster without it.

Carry 3: Re-routed from R11-CARRY-BEAT-RECORD carry 11 by the orchestrator's CARRY-ONLY-OPEN audit routing, 2026-12-09 (it was dismissed or sat on closeout cleanup, which is for tidy-ups only). Re-measure at your merge base. Text verbatim:

Moved from R11-CARRY-PLAN-PAGE carry 2 (0-based at roster f82b88a784) by the round-11 carry-absorb roster seat (owner order tvofi 2026-12-03, verbatim: "absorb them into live groups"; the 2026-12-02 ruling that nothing is deferred to round 12). Text verbatim:

Owner instruction 2026-11-13, amending the round-filter carry on this group (tvofi, verbatim: "for the permanent fix, future round items should be possible to view on a separate tab with a separate preliminary gantt"): the next round s groups are not dropped from the page but moved to a second tab of their own, with a preliminary Gantt of their own built from the same duration model, starting at the current round s planned closure and labelled preliminary. The current round s tab, its lanes and its closure figure stay free of them. Null control: adding a next-round group changes nothing on the current round s tab and adds one bar on the other.

Carry 4: Re-routed from R11-CARRY-BEAT-RECORD carry 12 by the orchestrator's CARRY-ONLY-OPEN audit routing, 2026-12-09 (it was dismissed or sat on closeout cleanup, which is for tidy-ups only). Re-measure at your merge base. Text verbatim:

Moved from R11-CARRY-PLAN-PAGE carry 3 (0-based at roster f82b88a784) by the round-11 carry-absorb roster seat (owner order tvofi 2026-12-03, verbatim: "absorb them into live groups"; the 2026-12-02 ruling that nothing is deferred to round 12). Text verbatim:

Owner 2026-11-13 (tvofi, verbatim: "The copy you send me tonight is the prototype of the permanent one, future round tab included"): the prototype is the two-tab page the round-10 orchestrator sent him that evening, built by the wrapper script the plan page's tab builder script in the session scratch s14/seat/replan-2000 (named in the handover); build the permanent page to that prototype, as rulings on it stand at the time.

Carry 5: Re-routed from R11-CARRY-BEAT-RECORD carry 13 by the orchestrator's CARRY-ONLY-OPEN audit routing, 2026-12-09 (it was dismissed or sat on closeout cleanup, which is for tidy-ups only). Re-measure at your merge base. Text verbatim:

Moved from R11-CARRY-PLAN-PAGE carry 4 (0-based at roster f82b88a784) by the round-11 carry-absorb roster seat (owner order tvofi 2026-12-03, verbatim: "absorb them into live groups"; the 2026-12-02 ruling that nothing is deferred to round 12). Text verbatim:

Moved from R10-TICK-RESIDUE-P3 carry 10 (0-based at roster f6ff22c373) by the round-10 round-end triage (triage: dev/programme/triage/r10-round-end.md#P753 at 2e17928032; ratified by tvofi 2026-11-15). Text verbatim:

From the s13 plan pre-read of PLAN.html at the 2026-11-10T01:14Z snapshot (plan_page.py over plan-live.json): (1) a group description holding markdown (RCA-FRICTION, RCA-STRUCTURE-BLIND) renders raw headings and loose lines, and one starting with a numbered list renders as "1." alone (PUMP-MODEL, TARIFF), so descriptions need a first-sentence or escaped rendering; (2) the slot strip prints "0 part merged" while 8 held rows read "part merged"; (3) the critical-path note says 46 open groups while the ledger rows sum 65 open. Control: render the page from that plan.json and count each figure against the rows; a fix makes each count equal its rows and leaves a page with no such groups unchanged. Carry: R10-TICK-RESIDUE

Carry 6: Re-routed from R11-CARRY-BEAT-RECORD carry 14 by the orchestrator's CARRY-ONLY-OPEN audit routing, 2026-12-09 (it was dismissed or sat on closeout cleanup, which is for tidy-ups only). Re-measure at your merge base. Text verbatim:

Moved from R11-CARRY-PLAN-PAGE carry 5 (0-based at roster f82b88a784) by the round-11 carry-absorb roster seat (owner order tvofi 2026-12-03, verbatim: "absorb them into live groups"; the 2026-12-02 ruling that nothing is deferred to round 12). Text verbatim:

Proposal PC-1113-05, routed here by the round-10 round-end triage (triage: dev/programme/triage/r10-round-end.md#P771 at 2e17928032; ratified by tvofi 2026-11-15). Re-measure every figure at this group's own base. Source text, verbatim:

- PC-1113-05 plan: closure figure counts post-closure R11-PRE groups; running groups shown as not started (stage words only); a serial after-edge prices parallel work as a sum

Carry 7: Re-routed from R11-CARRY-BEAT-RECORD carry 15 by the orchestrator's CARRY-ONLY-OPEN audit routing, 2026-12-09 (it was dismissed or sat on closeout cleanup, which is for tidy-ups only). Re-measure at your merge base. Text verbatim:

Moved from R11-CARRY-PLAN-PAGE carry 6 (0-based at roster f82b88a784) by the round-11 carry-absorb roster seat (owner order tvofi 2026-12-03, verbatim: "absorb them into live groups"; the 2026-12-02 ruling that nothing is deferred to round 12). Text verbatim:

Plan beat items (the batch's entries P753 and P794), routed here by the round-10 round-end triage (triage: dev/programme/triage/r10-round-end.md#P753 at 2e17928032; ratified by tvofi 2026-11-15). Re-measure every figure at this group's own base. Source text, verbatim:

The plan beat passes `--live-refs` and `--in-flight` (sweep line 1131); the local render-timeout raise in $HPO_STATE_DIR/s14/beat_extras.sh (150 to 420 s, sweep line 1196) is retired by this group; the plan page's tab builder script is the REPLACE target (this group's carry 2). The PLAN-CAP3 refusal after a stamp is by design and is answered by the round-11 roster file existing, not by code.
