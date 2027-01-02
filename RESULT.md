Fix done: 03f78fe6c094bc634310a764eee63642e752718a

R13-SEAM-LEARN-EVIDENCE, one commit on 8efefaa3be, on handoff-wip/r13-learn-evidence-d. BODY.md and TITLE.txt beside this file.

## Not met
- The condition "or m.unplanned_charge(split)" at coordinator.py:3566 stays. It is not a leftover: on an unplanned charge the attribution is by the tank and not "observed", so ran_hot_water is False. With the condition removed the interval's space power reads 3.0 kW where it read none (run here; tests/features.py pins it). Carry: dismissed: the premise does not hold
- mutation_table.py --scope changed --max 0 refuses: 117 unpinned sites the group adds (111 lines), none new from this commit's frozenset move. They are listed in BODY.md for mutation-autofix. Carry: dismissed: autofix pins once the request stands
- prepr.sh (scoped) refuses one step, merged tree: main moved past this base and no longer merges cleanly. Every other step passes. The red history was not read in this box. Carry: R13-SEAM-LEARN-EVIDENCE

## Finding 1: COMFORT is a standing kind only
Failing check first (tests/features_model.py): after a recent defrost the bias stayed -2.0 and the set-point change was not recorded; after the fix 0.0 and recorded; one that stands leaves both (null).
curve_floor.py, hours until the lowering is given up: before (the review's table) 3.5/13.5, 14.0/never, never in all 10 (30 min) and never in 5 of 10 (60 min); after, all cells equal v12.0.0, run here at both ends: identical output for 30 and 60 min intervals, defrost every 0, 30, 35, 40, 45, 60 min. Carry: dismissed: fixed and measured
The set-point share of refused reads follows by construction (refused only while a defrost stands, as v12.0.0); not re-measured. Carry: dismissed: same rule as v12.0.0

## Notes
- docs/configuration.md: replacing a meter resets its learner, adding or removing one resets nothing. Carry: dismissed: fixed in this head
- "one to two weeks" in how-it-works.md and the body. Carry: dismissed: fixed in this head
- Unanswered carries, answered in the body: coldest measured zone R13-ZONE-THERMOMETERS (not built, not re-measured); N12 already met on base; one sample one learner R13-EMITTER-KNOWN. Carry: dismissed: answered in the body
- pump_signals.py:743 has a check: only the defrost flag's change reaches the defrost window; with the condition forced true an online drop-out reads as a flag (False for None). Carry: dismissed: fixed in this head
- pump_signals.py:693 stays unsettled, as in the review. Carry: R13-SEAM-LEARN-EVIDENCE

## Join with R13-LEARNER-LAWS (7103de04b50f), throwaway tree
One conflict, tests/features_model.py. Right text: that branch's whole "#5184: a comfort weight ..." section goes before the "R13-SEAM-LEARN-EVIDENCE" section, which stays contiguous to sys.exit. Joined features_model.py: all 1332 checks pass. Carry: R13-SEAM-LEARN-EVIDENCE

## Runs at 03f78fe6c094bc634310a764eee63642e752718a
Scoped gate (GATE_SCOPE=auto): 45 scripts passed, 1 scoped out, entities.py and doc_claims.py whole among them; features_model.py 1326 checks. No budget raised.
