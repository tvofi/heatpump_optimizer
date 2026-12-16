Fix review: merge ac21fcb4e84c5a162c207cbe9fc7519cde308090

bus-nonce: 2c0358a1728821091cc8c8c1d805ddf1
pending-ci: prelude, cancel-superseded

Round 1 (first review, full scope). A root-cause record: no production, test or gated instrument line; the three probes sit under `dev/audit/` (INERT, closure.py:365).

## Evidence

- RESULT head: measured ac21fcb4e84c5a162c207cbe9fc7519cde308090, the PR's live head (REST pulls/4255); body names the same head. ev/HEAD.txt.
- RESULT merge: `git merge-tree --write-tree origin/main ac21fcb4e84c5a162c207cbe9fc7519cde308090` rc 0, no conflict. ev/mergetree.txt.
- RESULT mutation: vacuous_probe.py (proto/vacuous-probe) prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`; no production line, so step 1 draws no mutant. ev/gate.txt.
- RESULT gate scope: `closure.py select --files <the six changed paths>` prints `MODE: SCOPED -- 0 script(s) run, 41 scoped out`; all six paths are under INERT prefixes `dev/audit/` and `dev/programme/`. `tests/structure.py` prints STRUCTURE RATCHET PASSED; no budget file touched. ev/gate.txt.
- RESULT fold_ledger: `fold_ledger.py check` at the head prints 188 rca entries, 0 violations; `bugclasses.json` parses and carries R11-RCA-CLASS-OPEN-AXIS-D12. ev/gate.txt.
- RESULT versions: VERSION, manifest and RELEASE_NOTES.md untouched (empty three-dot diff). No claim file touched, no golden moved.
- RESULT cost figures re-derived: `blocks.py --since 2026-12-05 --now 2026-12-12T16:50:21+00:00` after fetching verdict/* prints exactly 294 verdicts, 114 blocked heads, 26 class-open, 17 axis; closed 13 sum 169.4 h median 13.3 h; open 4 accrued 33.8 h; 26.4 h/day. Null control (2026-11-01..2026-12-04) prints axis 0 of 36 class-open. ev/blocks.txt.
- RESULT language literals: `lang_subsets.py` at base b6d33394 prints 15, split as the body states (card.mjs 6, features.py 3, card_browser.mjs 1, features_model.py:1932, entities.py 10947/11007/11029, family_splits.py:101). `--diff` at both #4222 blocked heads 2e068d4f and 89f1a265 prints `SUBSET tests/features_surface.py:3220 missing=da,en,fi,nb`. ev/probes.txt.
- RESULT cells: `enumerate.py d12-cells --pairs` at base prints 22343 lines in 0.72 s here (body 0.86 s), holding `level language=da`, `pair CONF_LOWER_FLOOR_TEMP_ENTITY=absent & two_zone_mode=on` and `level CONF_HEAT_ENERGY_ENTITY=present`. `git grep -n "_last_house_sample\b" bbcb35e0 -- custom_components` prints 6 lines. `d12_reach.py --self-test` PASS. `git grep -i d12` over prepr.sh at base prints 0. `review_carry.py 2e068d4f 89f1a265` prints FRESH-REVIEW. ev/probes.txt, ev/gate.txt.
- RESULT not re-derived: the repaired control 61505848 is local to the RCA seat (body says so) and is not on origin, so its 0-line `--diff` reading is the builder's, unverified here. The d12_reach two-rule table (29/27/26 and 2/14/14 of 81), the 20-head shadow run (1 line on 18) and the cost-side minutes are the builder's measurements, not re-run.
- RESULT harness: no finder's harness applies (an RCA, no finding fixed); the three probes are the builder's instruments, disclosed as such and landed in-tree (step 9).
- RESULT D12: no custom_components/ or www/ line; no reachable axis, matrix not owed.
- RESULT red checks: owed-reds set read (`merge_train.py owed-reds`). classify polled 17:15Z-17:44Z every ~60 s, every line `WAIT ac21fcb4e84c5a162c207cbe9fc7519cde308090 pending: gate red: none` (ev/classify.log); no check has run at this head, so no red exists to answer.

## Notes

- Note: figure: the record says only D12.md among the finder/role briefs names `--ledger`; D1.md:16 and D8.md:23 also name an `enumerate.py ... --ledger TSV` join, for their own censuses. The claim holds for the d12-cells join, not for the flag. Carry: dismissed: wording of a proposal's background, no effect on the cause, state or cost test
