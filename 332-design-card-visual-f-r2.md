Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a designer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/designer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. PRODUCTION group R12-SEAM-card-visual-F (size L).
Design only: the architect note on the branch design/card-visual-f, never production code; design review reads it at your head before any fixer starts. Name in it which open work the fixer will stack on.
Start from origin/main, EXCEPT where your files overlap an open pull request or a job in flight in the same functions: then stack on that handoff, not on main, and say `stacked on <head>` in the body. Carry the D12 combination matrix (the supported setups, with a null control). Merge main only at a real conflict. Re-verify every finding at your base first; one that no longer reproduces is reported with the number, not fixed. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any prepr or handoff push. Open and edit no pull request. Instrument freeze: no new tooling. Post DONE and end.

Jobs in flight that touch the same areas: coord-stack-r12 (coordinator.py; handoffs r12-fix-4855-m1, r12-fix-4854-rebuild3, r12-merge3-4809, merge order in that sequence); fix-config-validation (config_flow.py, strings, translations; handoff r12-fix-config-validation); R12-NZONE-SCHEMA (option keys and schema; handoff r12-fix-nzone-schema).

Open pull requests touching your files:
- #4867 (fix/r12-owner-process-flow-overhaul-p3): www/heatpump-optimizer-card.js

## Roster brief
R12-SEAM-card-visual-F (plan/r12 revision 11). Seam: card. Findings: D4-s1-03, D4-s1-04, D4-s2-07, D4-s3-04 (round-12 register, cited by id). Shape: see the group's architect_note and dev/audit/rounds/round12/plan/PLAN.md at 7f2d990df5 revision 11. Files the fix is expected to touch: custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js. Re-measure every figure at your merge base. Finding text (revision 14): the round-12 claim, evidence and harness of D4-s1-03, D4-s1-04, D4-s2-07, D4-s3-04 are not on origin, which holds only id, class, severity and verdict. The round-11 files on main under the same ids (D4-s1-03, D4-s1-04, D4-s3-04) are different findings: never build from them. An id without readable text stays an open carry of round 12: name it as unbuilt in the body, and do not guess it, close it or call it dismissed. Judged catch-up finding (handoff/audit-r12-judge-catchup-d6-m2 e0e04b40, finder handoff/audit-r12-catchup-d6-m2 12b16f09): D6-s1-94 (low, P2): with a slot menu open in the enlarged view, one Escape closes the whole view, in 3 of 3 ways of opening the menu; docs/dashboard-card.md says it closes the menu and returns the focus. An unsaved edit survives, so low. Failing test first; the text goes with the behaviour in the same pull request. Judged catch-up finding (handoff/audit-r12-judge-catchup-d6-m2 e0e04b40, finder handoff/audit-r12-catchup-d6-m2 12b16f09): D6-s1-95 (low, N-dead-selector): the phone rule for the legend matches 0 elements in the open view, because the dialog is a sibling of ha-card: 6 rows at 375 px where one scrolling row is documented (2 at 1100 px). Failing test first; the text goes with the behaviour in the same pull request.

## Carries
- Behaviour D6-s4-01/whatif-sign (medium; handoff/audit-r12-judge-d5d6-late-b e141f933, JUDGE.json `behaviours`): A monthly cost range with ends of different sign is shown as one direction: ends +3 and -18 read "3–18 more per month". The signs are dropped and one end picks the word. Where: www/heatpump-optimizer-card.js WhatIfPanel.summary. Failing test first; one that does not reproduce at the merge base is closed with the number. The text that describes it is written in the same pull request.
- Behaviour D6-s4-01/tank-minimum-null (medium; handoff/audit-r12-judge-d5d6-late-b e141f933, JUDGE.json `behaviours`): A missing tank minimum is shown as 0.0 °C. Where: card WhatIfPanel.summary. Failing test first; one that does not reproduce at the merge base is closed with the number. The text that describes it is written in the same pull request.
- Behaviour D6-s4-01/lower-floor-percent (medium; handoff/audit-r12-judge-d5d6-late-b e141f933, JUDGE.json `behaviours`): The learned percentage of the lower floor leaves out the house scale. Where: card healthModelHtml. Failing test first; one that does not reproduce at the merge base is closed with the number. The text that describes it is written in the same pull request.
- Behaviour D6-s4-01/replay-partial-cost (medium; handoff/audit-r12-judge-d5d6-late-b e141f933, JUDGE.json `behaviours`): A partly measured cost is set against a full-day promise. Where: accuracy.py measured_since; card replayHtml. Failing test first; one that does not reproduce at the merge base is closed with the number. The text that describes it is written in the same pull request.
- Behaviour D6-s4-01/advisor-setpoint (medium; handoff/audit-r12-judge-d5d6-late-b e141f933, JUDGE.json `behaviours`): A set-point that does not cover the demand is recommended without saying so. Where: card advisorRows. Failing test first; one that does not reproduce at the merge base is closed with the number. The text that describes it is written in the same pull request.
- Behaviour D6-s4-01/fallback-pill (medium; handoff/audit-r12-judge-d5d6-late-b e141f933, JUDGE.json `behaviours`): The status says the pump follows its own curve while comfort or boost writes it. Where: card statusPill. Failing test first; one that does not reproduce at the merge base is closed with the number. The text that describes it is written in the same pull request.
- Behaviour D6-s4-01/unobservable-hidden (medium; handoff/audit-r12-judge-d5d6-late-b e141f933, JUDGE.json `behaviours`): A learned value is hidden on thermal-meter installs. Where: card healthModelHtml. Failing test first; one that does not reproduce at the merge base is closed with the number. The text that describes it is written in the same pull request.
- Behaviour D6-s4-01/charging-state (medium; handoff/audit-r12-judge-d5d6-late-b e141f933, JUDGE.json `behaviours`): The duty entity's space or hot-water answer is ignored. Where: card processRunState. Failing test first; one that does not reproduce at the merge base is closed with the number. The text that describes it is written in the same pull request.
- Behaviour D6-s4-01/history-one-failure (medium; handoff/audit-r12-judge-d5d6-late-b e141f933, JUDGE.json `behaviours`): One failed call turns history off for the session. Where: card HistorySource.fetchChunk. Failing test first; one that does not reproduce at the merge base is closed with the number. The text that describes it is written in the same pull request.
- Behaviour D6-s4-01/small-card-rows (low; handoff/audit-r12-judge-d5d6-late-b e141f933, JUDGE.json `behaviours`): Seven low card rows: set-point control not counted, configured features offered as off, missing ranking read as nothing to add, Hide opens, an estimate announced that is absent, a draft called saved, a clipped grade described as the mean. Where: card. Failing test first; one that does not reproduce at the merge base is closed with the number. The text that describes it is written in the same pull request.
- Unjudged leads of handoff/audit-r12-judge-d5d6-late-c 118d903a (JUDGE.json `leads`, numbered by position): (10) card:12389 bandEnvelope: The expected-error band is drawn across time with no data. (11) card:7598/7942 layout ports: Editor ports are under the touch and pointer minimum the comments say they get. (12) card:35 quietOverlapProblem: Non-English users see this refusal in English. (13) card:11924 now label: Now / measured labels do not follow a custom theme's text colour. (14) card:21759 tooltip clamp: Tooltip covers the crosshair on narrow charts. (15) card:15054 advisor empty state: A failed ranking tells the user nothing is left to add. (16) card:19753 picker failure path: Keyboard focus is lost after a failed assign. Reproduce each first; one that does not reproduce is closed with the number, and none is a defect until then.
- Text rule (owner, 2026-12-23; ADR-R12-049): when this diff changes what a sentence of these findings describes, write the sentence to the new behaviour in this same pull request and name the finding in the body. The finding stays with its text group, which corrects what is left. A finding here only shares a file with this group until your diff says more: D5-s4-11, D5-s4-12, D5-s4-16, D5-s4-18, D5-s4-20, D6-s4-01, D6-s5-14, #4532, #4525, #4387, #4388, #4393, #4527. Table: dev/audit/rounds/round12/plan/TEXT-PLACEMENT.md at 7f2d990df5.
- Behaviour part of D6-s1-96 (low; handoff/audit-r12-judge-catchup-d6-m2 e0e04b40): the click-to-assign hint is shown to a user who is not an admin, for whom it does nothing. Show it to an admin only. The finding stays with R12-TEXT-docs-mechanics.
- Duplicate D6-s1-93 of D6-s4-01 adds (handoff/audit-r12-judge-catchup-d6-m2 e0e04b40): the same statement in docs/dashboard-card.md:73; the pill still reads Fallback at main while boost writes the switch.
- Duplicate D6-s4-81 of D6-s4-01 adds (handoff/audit-r12-judge-catchup-d6-m2 e0e04b40): it happens on the default install: 60 degC is recommended with covers_heaviest_window false, and on 3 of 5 tank sizes with all else default.


## Revision 2 (first revise).
Your predecessor's note is at 275efae7 on the branch design/card-visual-f. Answer every point of the verdict below and give it back as a new commit on the same branch. The flag in S2 is measured_power or measured_heat, as the review asks: no wider flag, no owner ruling needed. Finding texts: design-input/r12-finding-texts 50a5698172, findings/D<n>.md; read yours before you hand off; an id without a section there stays an open carry, named as unbuilt, nothing more. If check scopes refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c; no other scope edits. tests/features.py has about 30 text units left in its scope: new checks and comments go into the features_* files.

## The verdict, in full
Design review: revise 275efae7c3348f3e3aec3c97585cae3e733eedb9 product-tradeoff-regression: S2's observable flag also turns the row on for installs with no meter at all, which no finding names and the note's own matrix denies

Round 1. Read against `origin/main` `9f4fa043ef`; production code there equals the note's base `7e94959af0`. The owners, S1, S3 and S5 to S8 hold, and one pull request of size L is workable. Three points are to be answered; each is small.

## Revise points

1. **product-tradeoff-regression: S2, `heat_loss` observable flag.** The note defines it as `learner_unmetered(config) is None or probe_install(config).measured_heat`. `learner_unmetered` (`thermal_model.py:1670`) answers whether the learner may run, not whether its value is measured: it is None without a switch (through `can_duty_cycle`, unless declared on/off) and with a switch alone. Both functions run on main:

   | setup | today | the note's flag | heat measured |
   |---|---|---|---|
   | nothing assigned | unobservable | **observable** | no |
   | heat pump switch only | unobservable | **observable** | no |
   | space set-point only | unobservable | **observable** | no |
   | switch and set-point | unobservable | unobservable | no |
   | switch, declared on/off | unobservable | unobservable | no |
   | heat meter, with or without control | unobservable | observable | yes |
   | power meter | observable | observable | no (power is) |

   The behaviour D6-s4-01/unobservable-hidden and its verifier row name one install: a thermal meter and no power meter. The first three rows change what the card claims on the plainest installs, against the rule in the card's own comment (C:14995, #2499) and `docs/dashboard-card.md:900-903`. The section 5 row "heat meter ... absent: unobservable text" is then false.
   Wanted: the flag is `measured_power or measured_heat` of `probe_install`; the three no-meter rows above join the null control in `tests/entities.py`. If the wider flag is intended, it needs a finding and an owner's ruling first.
   Carry: R12-SEAM-card-visual-F (item dr-1)

2. **harness: S4, the finder's duty word is not cured.** Row 10 lists `space` as read as unknown, and the verifier's row is that state (`harnesses/s4/rows.tsv:2` at `adcd13e8ca`). S4 reads the duty over `pump_mode._DUTY_WORDS`, which has `heating`, `heat` and `space heating` but not `space`: `served_duty("space")` is None on main, so that cell stays unknown after the fix. `dhw`, `hot_water` and `defrost` are in the table.
   Wanted: say which it is. Either `space` is outside the backend's vocabulary, so the cell stays unknown by design, the test drives `heating`, and the body says the finder's `space` cell does not move; or the word is added in `pump_mode.py`, with that file and its backend effect on `pump_signals.py:428` in the note.
   Carry: R12-SEAM-card-visual-F (item dr-2)

3. **harness: no rendered previews.** `design-review.md` step 4 wants them before `approve` for reshaped card views, and the note says it has none. The legend goes from 6 wrapped rows to one scrolling row on a phone, the tooltip's rows wrap, and there is a new pill.
   Wanted: with the note, previews of the legend, the tooltip and the comfort/boost pill, light and dark, 375 and 1280 px. The legend and tooltip also with and without hot water and the lower floor, since those change the chips and rows. The ports have no visible change and need none.
   Carry: R12-SEAM-card-visual-F (item dr-3)

## What the fixer stacks on

- **#4905 is the only open pull request that changes card files** (head `afc15947a3`, handoff `238dd63fe8`; opened after the note, so the note's "no open pull request" is out of date). It changes `LayoutEditor`'s closest-layout match at C:21677-21705 and `tests/card.mjs` near 5291 and 16615. No row of the note is in that function.
- Stack on #4905's head if it is still open at dispatch, else start from main. Line numbers after C:21705 move by 5: rows 19 and 25.
- `handoff/r12-fix-config-validation` (`b7adcdb326`) and `handoff/r12-fix-4855-m1` (`885689e75a`) are on origin now. Both change `coordinator.py`, neither the `AccuracySample(` call; the first also changes `tests/entities.py`. `handoff/r12-fix-nzone-schema` adds two lines to `tests/entities.py`. None changes card files or needs stacking on.
- #4854, #4879 and #4880 change other classes of `sensor.py` than `ModelStatusSensor` and `OptimizationStatusSensor`; #4854 and #4859 change one paragraph of `docs/dashboard-card.md` near line 149, which the note does not touch. #4845 changes lines beside the `AccuracySample(` call, not the call. No open pull request changes `accuracy.py`.
- R12-MOVE-M5-CARD-SPLIT waits for this group's merge, as ADR-R12-044 orders it; then R12-NZONE-CARD-DOCS.
- Carry: R12-SEAM-card-visual-F (item dr-4)

## Findings re-verified at main

"Run" is a script of this seat calling the card's or the module's own functions; "read" is the code only.

| rows | result |
|---|---|
| 1 | run: +3 and -18 give "3–18 more"; -18 and +3 give "3–18 less"; 0 and +48 give "about the same" |
| 2, 3 | run: null tank "0.0 °C (-45.0)"; null room 0.0; null starts "null compressor starts"; a refusal with no figure says "previous estimate" |
| 6, 7 | run: the table in point 1; the control predicate is true for switch or set-point; the card's test is read |
| 9 | run: the pill is Fallback whenever both plans read "no plan", with no look at the mode. The supply write was not re-run |
| 10 | run: `space`, `dhw`, `hot_water` and `defrost` leave the pump state null |
| 11 | run: after one rejection a second `ensure` makes no call |
| 23 | run: an English sentence with no language input |
| 25 | run on the placement arithmetic, 320 px chart, 15 positions: covers 4 with a 200 px box, 11 with 280 and 13 with 300. The note's 12 is in line with a wide box; its box width is not stated |
| 4, 5, 8, 12-22, 24 | read: the code does what the note says. The note's browser figures were not measured again |

## Every carried item has a disposition

- D6-s1-94, 95, the behaviour part of 96, 93 and D6-s4-81: rows 17, 18, 19, 9 and 12.
- The nine medium behaviours of D6-s4-01: rows 1, 2, 5, 6, 8, 9, 10, 11, 12. The seven small rows: 3, 4, 7, 13, 14, 15, 16. Leads 10 to 16: rows 21 to 25, 14 and 20.
- D4-s1-03, D4-s1-04, D4-s2-07, D4-s3-04: unbuilt, correctly. This seat also found no round-12 text for them. The register rows with text under the first, second and fourth id belong to round 11.
- Sibling designs: no other open `design/*` note claims these functions.

## Notes for the fixer

- `measured_heat` is also true for a heat entity marked as estimated; `metered_heat_basis` leaves it out (#4671). Pick one for the flag and say why. Carry: R12-SEAM-card-visual-F (item dr-5)
- S4 with #4854: that pull request gives comfort a fixed duty in `pump_arbiter._planned_duty`. Run `supply_on_without_plan` again on the merge base before the boost-switch choice. Carry: R12-SEAM-card-visual-F (item dr-6)
- Row 25: name the box width in the test, since the count depends on it. Carry: R12-SEAM-card-visual-F (item dr-7)
- #4525 lists other stale rows of `docs/dashboard-card.md`; correct only the sentences this diff changes and name it in the body if one of its rows is among them. Carry: R12-SEAM-card-visual-F (item dr-8)
- S7's admin hint: the plumbing and tank bars are already hidden from a non-admin by their wrappers, so the hint is the one open site found there. Carry: dismissed: no change needed (item dr-9)



LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-card-visual-f-r2`