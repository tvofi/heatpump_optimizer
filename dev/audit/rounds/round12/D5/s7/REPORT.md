# D5-s7, audit round 12

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`. Scope: `tests/features.py`, steps D5.M1 to D5.M4.

## Method

`text_ledger.py` lists the units. M1 to M3 have no units here, because the file is not a reader document. For M4, `battery.py` resolves every cited path and symbol, `c5.py` measures sentence length, `constants.py` compares stated constants, and `claims.py` runs the suite's own spans and reads each listed claim off the live values. `stale.py` drives production for the contradicted units. `ledger.py` joins the results into `ledger.tsv`.

## Coverage

| step | universe | examined | not reached |
|---|---|---|---|
| D5.M1 | 0 | 0 | 0 |
| D5.M2 | 0 | 0 | 0 |
| D5.M3 | 0 | 0 | 0 |
| D5.M4 | 4460 | 482 | 3978 |

Redispatched items: D5.M1 0 examined, 2 not reached, D5.M3 0 examined, 6 not reached, D5.M4 81 examined, 122 not reached. The items on other files, and those spanning a whole earlier scope, are outside this round's one-file cell set (owner ruling 2026-12-19) and were not measured.

## Findings

### D5-s7-01 tests/features.py: 15 comment units state 20 facts the code contradicts

Severity low, hygiene, class guess I5.

15 comment units of tests/features.py state 20 facts (constant values, defaults, line citations, symbol names and homes, a path, a signal rank) that differ from what production delivers.

Values: FREQ_MAX_KW_PER_HZ stated 1.5, code 1.0 (line 70090); default hot-water tank stated 300 L, code 200 L (20405); 1e-6 called two orders under 1.16e-05, it is 11.6 times (64657). Citations: climate.py:281 for async_set_temperature, now at 315 (42587, 43081); thermal_model.py:2716 (17327); five planner methods filed under optimizer.py, now in dhw_planner.py (64657); tools/audit/w5-partition/partition.py, now tools/coverage/partition.py (58616). Files no longer or never tracked, cited without a commit: repro_loaders.py (786), BLOCKED.md (81034, 81341), dev/programme/designs/R10-CEILING-PROBE.md (93650). Names: EULER_STABILITY_MAX_RATIO, now EULER_MONOTONE_MAX_RATIO with bound 1.0 (7490); _feedback_sent, which no module defines (92789). Behaviour: three planner methods said to read max(ua, 1e-6), none does (65425); a power or frequency signal said to outrank the flow meter, production returns the metered 5.22 kW beside both (83954). Three more units need the suite's own fixtures, so claims.py --only measures them and the count above leaves them out: line 56027 states 2.34 % per kW of prior, production gives 27.6 % per kW (3caa3bc222); line 17724 states that at cop_scale 0.6 the plan sits 0.017 K under the floor, it sits 0.091 K above (3964920480); line 11048 puts the slab's settlement ceiling around 28 C, this block's fixture gives 23.1 C (b2b50ac272).

- Harness: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s7/stale.py` gives 20 stale facts
- Perturbation: stale.py --perturb freq: freq_control.FREQ_MAX_KW_PER_HZ 1.0 -> 1.5 in memory, the value the unit at line 70090 states; observed 19
- Fix scope: Comment-only edits in tests/features.py. Name the symbol without its value or line number where the code beneath already pins it.

### D5-s7-02 tests/features.py: 169 comment units hold a sentence over 40 words

Severity low, hygiene, class guess N-comment-style.

169 of the 4460 comment and docstring units of tests/features.py hold a sentence longer than the 40 words D5 criterion C5 allows; the longest is 85 words.

Clauses are chained with dashes, commas and parentheses. The count is conservative: colons, semicolons, blank comment lines, list markers and trailing comments all end a sentence.

- Harness: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s7/c5.py` gives 169 units
- Perturbation: c5.py --split: break each sentence at its commas and dashes in memory, the edit a fix makes; observed 0
- Fix scope: Comment-only: split the listed sentences. No test logic changes.

## Non-findings

- The other statements read off the live suite namespace are true, the new and re-dispatched units among them. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s7/claims.py`: claims=80 true=74 false=6 error=0; every false row is in D5-s7-01. The rows were taken over several runs of the table (--only), not one. No suite check beside a claim is red
- The suite itself holds on the export apart from one harness gap: the export has no .git, so structure.py records recorded_at as unknown and the #363 check cannot pass. `PYTHONPATH=tests/hastub python3 tests/features.py`: 6487 of 6488 checks ok
- Constants, defaults and limits stated by 48 other comment units equal production. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s7/constants.py`: constants=48 constants_false=0; 4 false under --set const.WATER_SPECIFIC_HEAT=0.0012
- Paths and symbols cited in comments resolve, apart from the units in D5-s7-01, names of external or past artefacts, and test-local vocabulary. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s7/battery.py`: 183 paths and 2631 symbols checked; 10 and 15 units flagged, all read
- Of the six cited constants battery.py flags, five are its own parsing gaps (a timedelta, an alias, a clock time, a reciprocal). `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s7/battery.py --tsv OUT`: units_C1n=6; one is real, in D5-s7-01

## Candidates read, not measured

C4, history over half, by line: 11023, 13000, 14153, 18100, 28275, 29340, 37809, 41107, 41195, 47741, 48485, 52371, 53771, 54050, 55624, 55785, 56264, 69639, 72247, 73971, 86349, 98368.

C3, restates its statement, by line: 5830, 6110, 6143, 9346, 18033, 18035, 20525, 20992, 22730, 23708, 24897, 25745, 27680, 33987, 44443, 45248, 49130, 55276, 57605, 62745, 76881, 76886, 76891, 88742, 88754, 90165, 90483, 96874.

C5, a private label the repository does not define, by line: 36 units cite a `carry` by number or hash, or a file of a past work item; examples 12818, 42908, 44738, 45422, 79279, 79436, 81034, 81341, 96407.

## Unfinished

- D5.M4: C1 truth was not executed for 3978 units, listed by line range in not_reached. Their paths, symbols, cited constants and sentence length were checked.
- D5.M4: C3 (restatement) and C4 (history over half) have no executed check. Delegated readers read every unit that is more than a lint marker or rule once, and the candidates are listed in REPORT.md, unmeasured. For lines 66625 to 85420 the C3 reading did not open the statement under the comment.
- D5.M4: Issue numbers cited in comments were not resolved, because this seat does not read GitHub.

## Leads

- D5-s4, `custom_components/heatpump_optimizer/thermal_model.py` `ThermalParameters.nameplate_power_floor_kw`: The docstring calls the floor a third of nameplate; the code is 0.3 of it (4.2 kW on 14 kW, where a third is 4.67). Comments in tests/features.py repeat the word beside the right number.

## Exposure

Read by instruction: the roles, D5, D6 step 3 and criteria briefs, and dev/audit/README.md. Nothing under docs/ was read. Unintended: a whole-tree symbol search at the baseline printed about ten lines from the round 11 D5/s7 report, its triage table and a few other earlier-round files. They showed that a round 11 finding on this file existed, with fragments of its text, including the _feedback_sent name, which battery.py had already flagged from the tree. A history search for four file names also printed ten commit titles. No earlier report was opened. Comments in the file cite earlier finding ids.
