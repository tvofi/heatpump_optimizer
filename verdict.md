Fix review: merge 0e25deb81beb21d4c5efee95ff550e95369867f9

bus-nonce: e3cc5c3cd01bb1a8f21bf736b067d85f

Round 1 (full scope, first round). Measured at head 0e25deb81beb21d4c5efee95ff550e95369867f9, base 39c91a61a1e0369ca897c03a7934433ffcdc4196. The diff is measurement-only: `dev/audit/harnesses/case_select_p3_gain.py` (new), the `tests/closures.json` INERT READS entry, and the delivery row. No `custom_components/`, workflow or policy file is touched.

## Evidence

- RESULT ci: `merge_train.py classify 0e25deb81beb21d4c5efee95ff550e95369867f9 --pr 3986` -> `GREEN ... pending: none red: none` (ev/classify.log). `tests / nightly-status` is red but outside the `owed-reds` set (ev/owed-reds.txt), so no answer is owed.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` exits 0 against origin/main 8801b48bd6 (ev/merge-tree.txt).
- RESULT version: VERSION, the manifest, RELEASE_NOTES.md and tests/golden are untouched (0 diff lines, ev/version.txt). Neither claim file moves, so no env_drift comparison is owed.
- RESULT mutation (step 1): `selftest` at the head prints `SELFTEST PASS` rc 0. The body's two mutants fail it: SKIP predicate -> `True`, and missing span priced at `0.0`. Three more of mine also fail: the share inverted (`not in sel` -> `in sel`), a FULL plan priced at share 1.0, and the `word` write dropped. The null docstring mutant passes (ev/mut-*.txt).
- RESULT bound direction (step 6, read): I checked `lb_plan` against `case_select.plan`. Its FULL arms (header hash, gate/table/runner file, repeated title with a moved instance, script absent at the day ref) are a subset of `plan`'s. Its `edited` is the hash moved against the day ref's text, which is what a table recorded at main@(T-24h) compares. `draw` is keyed per id, so drawing over a superset domain selects nothing `plan` would leave out. `needs` uses static edges only, a subset of `plan`'s static plus recorded edges. So the selection is a subset of `plan`'s on any `day` table, and the unselected share is an upper bound, as claimed.
- RESULT static bound, re-derived (ev/bound-static-syn.txt): `bound --ref 39c91a61a1 --runs <synthetic, 1 s per script>` prints mean shares features.py 0.0018 over 62 merges, entities.py 0.0212 over 87, features_plan.py 0 over 35, features_surface.py 0 over 34. The merge counts and features.py's share equal the body's. Stale days are features.py and entities.py on 6 of 7 days, the other two on 2, also equal. With no day tables, entities.py's large shares sit in #3889 (0.867), #3887 (0.863), #3871 (0.073) and #3875 (0.034), all on day refs 0f63320c96 and 97026ed8cf. These are the body's "four merges", and they are what makes the day tables decisive.
- RESULT day tables, re-recorded independently: `record-day --tree <checkout at REF with this head's tests/case_select.py> --script tests/entities.py` under `PYTHONPATH=<tree>/tests/hastub` prints `script exit 1, 64 of 64 spans recorded -> kept` at both refs. That matches the body's line. The sha1s differ from the body's (5ff4b088bb / c52a5dbb77), as recorded timings must (ev/DAY_*.json, ev/day-sha1.txt, ev/record-day-*.tail.log).
- RESULT day-table bound (ev/bound-day-syn.txt): with my recordings, entities.py's mean share is 0.0001 over 87 merges, equal to the body's. Of the 20 day-table merges, 17 read FULL, and 12 of those are header arms (8 `header's text differs`, 4 `the header reads ...`), equal to the body's 12 of 20. #3887 and #3889 plan scoped with 64 of 64 spans selected.
- RESULT cost arithmetic: (6x952 + 6x644 + 2x2 + 2x2)/7 = 1369.14 s, which equals cost_day_lb 1369.1 given the body's medians and my stale-day counts.
- Not re-derived: the `runs` arm's per-attempt seconds (N_S 578/686/124/81, 1320 runs, 2347 attempts, 37 unread), the median FULL seconds 952/644/2/2, and so the s/day products 173.6 / 260.1 / 166.7 / 6.9. That needs on the order of 10^4 API reads. The verdict does not turn on them: to reach cost_day_lb at share 0.0018, features.py would need about 5.3e6 window seconds, roughly 9200 s per attempt against a 952 s median.
- Not re-run: the `--fraction 0.0` / `1.0` null rows, and the perturbed-table must-move control on #3887 (a scratch table, not committed).
- RESULT structure: `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED` (ev/structure.txt). `ci_predict.py` predicts no red (ev/ci_predict.txt).
- RESULT class (step 6): the PR is one census harness; no enumeration rule is named or owed, so this is a one-seam class.
- RESULT harness (step 9): the harness is committed at the head. It is the fixer's instrument (the finder's census per design 708c6fc7 section 6), disclosed as such in the body.
- RESULT carry (step 10): the body carries Carry 0-4 to R11-CI-CASE-SELECT-P4. The packet's carry_audit prints `R11-CI-CASE-SELECT-P4 resolved on origin/handoff/audit-r11-roster`, 4 routed, 0 unrouted.
- RESULT metric (step 14): the only moved instrument is `tests/closures.json` `inert_reads/tests/harness_headers.py`, which gains the new harness. Deleting the harness removes the need for that entry, so the move is earned.
- RESULT head (step 7/12): the body names 0e25deb81b as head (code head bf2b21e4e2 plus the delivery row). The PR head reads 0e25deb81b at verdict time.

## Notes

- Note: figure-stale: the body's gate scope line `MODE: SCOPED -- 0 script(s) run, 36 scoped out` does not hold at bf2b21e4e2 or 0e25deb81b. Both print `MODE: SCOPED -- 2 script(s) run, 34 scoped out` (doc_claims.py and entities.py), because `tests/closures.json` changed and is in both closures (ev/closure-select*.txt). CI's gate is green at the head. Carry: dismissed: paperwork; the scope is computed by CI at each head and the gate is green

## Findings

- The harness's selftest exercises only `parse_log` and `unselected_share`; `lb_plan`, `day_plan`, `bound` and `record_day` are uncovered, so any mutant there survives `selftest`. I checked the bound's direction by reading `lb_plan` against `case_select.plan`, and re-derived its decisive shares with independent recordings (Evidence). A later census re-run rests on the same code. Carry: dismissed: measurement-only harness whose figures were re-derived independently at this head; the re-running seat re-measures per Carry 4
- `unselected_share` prices a span the table lacks at the script's largest span seconds and calls this "from above". That holds only when such a span is unselected; when it is selected, the heavier denominator lowers the share. At the measured margin (gain_day_ub 173.6 s vs cost_day_lb 1369.1 s) it cannot reverse the verdict. Carry: dismissed: cannot move the stop-rule verdict at the measured margin, and the harness is measurement-only
