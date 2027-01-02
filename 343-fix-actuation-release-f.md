Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a fixer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. PRODUCTION group R12-SEAM-actuation-release-F (size M).
Push to refs/heads/handoff/r12-fix-actuation-release-f and the body with tools/audit/seat/body_push.sh. No budget is raised without stopping and saying so.
Start from origin/main, EXCEPT where your files overlap an open pull request or a job in flight in the same functions: then stack on that handoff, not on main, and say `stacked on <head>` in the body. Carry the D12 combination matrix (the supported setups, with a null control). Merge main only at a real conflict. A fixer on the critical path does not wait for a dependency: build on the predecessor's trial or handoff head, and say `waiting: <what>` in a progress line if you cannot. Re-verify every finding at your base first; one that no longer reproduces is reported with the number, not fixed. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any prepr or handoff push. Open and edit no pull request. Instrument freeze: no new tooling. Post DONE and end.

Jobs in flight on coordinator.py: fix-cycle-lifecycle, fix-actuation-step (handoff 7174152c), fix-m2-p1 (published_plan cut), fix-learners-sysid-f, fix-money-settlement, fix-services-repairs-f, fix-config-validation.

Open pull requests touching your files:
- #4910 (fix/r12-fix-nzone-schema): __init__.py, coordinator.py, heat_curve.py, off_restore.py, pump_arbiter.py, tests/features_actuation.py
- #4909 (fix/r12-merge2-regret-installs): __init__.py, coordinator.py, heat_curve.py, off_restore.py, pump_arbiter.py, tests/features_actuation.py
- #4908 (fix/r12-fix-plant-shape-f-p2): coordinator.py, heat_curve.py, off_restore.py, pump_arbiter.py, tests/features_actuation.py
- #4880 (fix/r12-seam-climate-state): coordinator.py, heat_curve.py, off_restore.py, pump_arbiter.py, tests/features_actuation.py
- #4879 (fix/r12-seam-plan-breach-surface): __init__.py, coordinator.py, heat_curve.py, off_restore.py, pump_arbiter.py, tests/features_actuation.py
- #4858 (fix/r12-seam-structure-counters-r2): coordinator.py
- #4809 (fix/r12-seam-money-tariff): coordinator.py

## Roster brief
R12-SEAM-actuation-release-F (plan/r12 revision 14). Follow-on to R12-SEAM-actuation-release (#4854), whose body lists these round-12 findings as not built because their text could not be read: D1-s2-08, D1-s3-73, D1-s3-78, D16-s3-03, D16-s3-04, D16-s3-05. Unreleased holds and swallowed failures at the release owner the parent lands. The file list is the seam's, an estimate until the finding texts are readable. Dispatch when the parent has merged and the texts are readable. Re-measure every finding at your merge base: one the parent's merge already cured closes with the reading. The parent's approved shape (ADR-R12-008) is this group's. Closes the class roll-ups #4765 and #3749 (N-unreleased-hold) once its three members are fixed (ADR-R12-029). Finding text: the round-12 finding texts are at design-input/r12-finding-texts f6b271e8, findings/D<n>.md (claim, seam, metric with reading, perturbation per id). Read yours before you hand off and build them. An id without a section there stays an open carry: name it as unbuilt, nothing more. Judged catch-up finding (handoff/audit-r12-judge-catchup-d6-m2 e0e04b40, finder handoff/audit-r12-catchup-d6-m2 12b16f09): D6-s1-84 (medium, N-unreleased-hold): 9 of 9 moved actuators are not written back when Home Assistant stops, which docs/configuration.md and docs/heat-curve.md promise in three passages and README.md denies. The control, an entry unload, writes them back. The owner chooses first: restore on stop, or correct the three passages and the comment in __init__.py. Until that answer is recorded, build neither half. A restore on stop follows the ordered unload of ADR-R12-008. Failing test first; the text goes with the behaviour in the same pull request.

## Carries
- Behaviour D6-s6-13/cold-room-circulation (medium; handoff/audit-r12-judge-d5d6-late-b e141f933, JUDGE.json `behaviours`): A cold listed room does not hold the circulation pump on. Where: pump_schedule.py. Failing test first; one that does not reproduce at the merge base is closed with the number. The text that describes it is written in the same pull request.
- Behaviour D6-s6-14/circulation-restore (low; handoff/audit-r12-judge-d5d6-late-b e141f933, JUDGE.json `behaviours`): A circulation pump that could not be read is switched on by the restore. Where: off_restore.py. Failing test first; one that does not reproduce at the merge base is closed with the number. The text that describes it is written in the same pull request.
- Text rule (owner, 2026-12-23; ADR-R12-049): when this diff changes what a sentence of these findings describes, write the sentence to the new behaviour in this same pull request and name the finding in the body. The finding stays with its text group, which corrects what is left. A finding here only shares a file with this group until your diff says more: D5-s4-03, D5-s4-04, D5-s4-05, D5-s4-06, D5-s4-11, D5-s4-13, D5-s4-14, D5-s4-15, D5-s4-18, D5-s4-20, D5-s5-03, D5-s5-13, D5-s5-14, D5-s9-01, D5-s9-02, D6-s4-01, D6-s6-08, D6-s6-12, D6-s6-13, D6-s6-14, D6-s8-01, D6-s9-01, D6-s10-01, D6-s11-14, #4532, #4376, #4519, #4522, #4387, #4388, #4389, #4393, #4527. Table: dev/audit/rounds/round12/plan/TEXT-PLACEMENT.md at 7f2d990df5.

BASE: main b3809bfe1ab79c8c7047722d811c40d2c723494a (the predecessor group has merged; this replaces any other base named above). Say `stacked on <head>` only if you stack on an open head.

D6-s1-84, decided under mandate 7995383668: correct the three passages and the two code comments; no write to the pump on a Home Assistant stop. The fallback `power switch back on at a stop` is an open question to tvofi, not part of this group: name it as not built. The text below, the failing test and the companion check included, is the reviewer's; its last section (wording of the two comments) is a proposal you may tighten.

D6-s1-84: correct the docs and leave a Home Assistant stop as it is, with no write to the pump.

## Failing test to start with (tests/features_actuation.py)

Let the optimizer move the actuators, call harness.ha_stop, and count those not written back. Then read the three passages: any that names a Home Assistant stop as a time of write-back must match that count being 0. It should fail today (the finding measured 9 missing) and pass once the text is right.

Beside it, a check that should already pass: after the stop, a new start on the same store and then Off writes back the values from before the first write. That pins the sentence below about the next start. The new docs reads must be in the script's measured closure.

## Corrected text

a. docs/configuration.md:1022-1024
"Turning **Optimizer active** off, and every unload (a reload after an options change, or a disable), writes that value back. Home Assistant stopping or restarting writes nothing: the pump keeps the last values it was sent, and your own value is kept for the next time you turn the optimizer off or it unloads. Before a long planned stop, turn **Optimizer active** off first."

b. docs/heat-curve.md:216-218
"Switching the optimizer to off writes 0 to the entity, and so does unloading the integration (a reload after an options change, or a disable), so the curve is back where the controller had it. Home Assistant stopping or restarting writes nothing: the last offset stays until the optimizer runs again."
Same passage, lines 223-227, replace both sentences with:
"A write made before a crash or a Home Assistant stop is restored at the first off or unload after the next start. A write back that fails is logged and kept for the next off or unload."

c. docs/heat-curve.md:290-292
"Switching the optimizer off, and every unload (a reload after an options change, or a disable), writes the baseline back to the entity it was read from, even if you have since named another entity or cleared it; the new entity is only read and written after that. Home Assistant stopping or restarting writes nothing: the entity keeps the last value, and the baseline is kept for the next off or unload."

The same fix should correct two code comments: __init__.py:421 ("a Home Assistant stop included") and the last sentences of off_restore.py's docstring ("Home Assistant stopping changes nothing: the target integration may already be gone"). configuration.md:1043-1045 is right as it stands.

## Wording for the two comments (new here, not in the 05:46Z message)

- custom_components/heatpump_optimizer/__init__.py:420-421, the first sentence of the comment: "The off rule's unload half (tvofi, 2026-11-07): what the optimizer wrote is restored as it lets go. A Home Assistant stop runs no unload, so it writes nothing (D6-s1-84)."
- custom_components/heatpump_optimizer/off_restore.py, the last sentence of the module docstring: "A Home Assistant stop runs no unload and restores nothing: the armed set stays on disk, and the first off or unload after the next start restores it."


Finding texts: design-input/r12-finding-texts f6b271e8, findings/D<n>.md; read yours before you hand off and build them (where a section's ruling differs from the claim, the ruling holds); an id without a section there stays an open carry, named as unbuilt, nothing more. If check scopes refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c; no other scope edits. tests/features.py has about 30 text units left in its scope: new checks and comments go into the features_* files. Design: size M and the roster row names no architect note, so none is owed; a finding that falls outside the parent's approved design is named and not built without a reviewed addendum.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-actuation-release-f`