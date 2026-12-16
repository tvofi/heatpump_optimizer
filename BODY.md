Adds the round-11 re-intake judge batch b1 as evidence under `dev/audit/rounds/round11/REINTAKE/`: `JUDGE-reintake-b1.json` (judge `1ae846ba9a`), `register-reintake.md` (the 15 judged findings and the 14 leads re-ruled) and `routing.tsv` (one destination per finding). Evidence only: no code, no roster, no brief changes. The three files are covered by `tests/closure.py`'s `dev/audit/` INERT prefix. `Closes` nothing. `routing.tsv` names roster groups; their pull requests (#4174 dhw-seeds, #4163 test-barriers, #4169 card-slot-floor, #4166 unload-reap, #4164 docs) landed or opened from the roster, not from these files. Figures in the register are snapshots at main c6e70c0b9c; re-measure at the merge base.

## Head

e6acf94d8c48c30c6d0da603c57dac8f1dcb9f67

## Mutation proof

n/a: evidence files only, no code to break.

## Null control

n/a: no quantified claim is made here; the measurements are the judge's, recorded in `register-reintake.md` with each row's perturbation.

## Figures

none

## Red checks

none

## Forward-carry

- D0-s1-01 (verified, open at main): seeds challenger gap on the two-zone DHW plan. Carry: dismissed: group R11-REINTAKE-dhw-seeds already built and merged by #4174
- D1-s1-02 (verified, open at main): unload runs shutdown once, not LIFO-awaited. Carry: dismissed: group R11-REINTAKE-test-barriers already built and merged by #4163
- D4-s1-02 (weakened, fixed at main by 123db89390): tooltip spill. Carry: dismissed: fixed at main, spill renders 0 of 72
- D4-s1-04 (weakened, open at main): slot hit targets under the floor at 375/coarse. Carry: dismissed: group R11-REINTAKE-card-slot-floor already built and merged by #4169
- D5-s1-01 (weakened, open at main): two-tank docs rule mismatch. Carry: dismissed: group R11-SEAM-docs already built by #4164
- D5-s1-02 (weakened, open part at main): control-path count phrases. Carry: dismissed: group R11-SEAM-docs already built by #4164
- D5-s1-03 (verified, open at main): missing page 'Grid costs'. Carry: dismissed: group R11-SEAM-docs already built by #4164
- D5-s1-04 (verified, open at main): doc says over-bound grid-fee component 'not refused', page refuses it. Carry: dismissed: group R11-SEAM-docs already built by #4164
- D13-s1-01 (weakened, open at main): verdict reader misses bus-only verdicts. Carry: dismissed: held as P-R11-REINTAKE-INSTRUMENTS (an out-of-tree proposal) for round-end triage (instrument freeze)
- D13-s3-01 (weakened, open at main): CFR exclusion keyed on a name that removes nothing. Carry: dismissed: held as P-R11-REINTAKE-INSTRUMENTS (an out-of-tree proposal) for round-end triage (instrument freeze)
- D13-s3-02 (unreproduced, harness void: stated perturbation leaves 186 unmoved): nothing folds. Carry: dismissed: harness void under judge.md step 2
- D13-s3-03 (verified, open at main): head-only cost surface omits 0.893 of paid seconds. Carry: dismissed: held as P-R11-REINTAKE-INSTRUMENTS (an out-of-tree proposal) for round-end triage (instrument freeze)
- D14-s2-04 (verified, open at main): prepr.sh sed-extracted block 1a3 fails bash -n. Carry: dismissed: held as P-R11-REINTAKE-INSTRUMENTS (an out-of-tree proposal) for round-end triage (instrument freeze)
- D14-s3-02 (verified, open at main): unload/reload leaves orphaned jobs unreaped. Carry: dismissed: group R11-REINTAKE-unload-reap already built and merged by #4166
- D14-s3-03 (weakened, open test-gap part): P10 barrier misses the whatif reference-day mutant. Carry: dismissed: group R11-REINTAKE-test-barriers already built and merged by #4163
- LEADS.md line 105 reopened to D0-s2 and line 239 reopened to D11-s2 as live leads, unmeasured here. Carry: dismissed: returned to their dimensions open, no roster destination of their own

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
