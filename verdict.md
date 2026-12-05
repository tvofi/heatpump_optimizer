Fix review: blocked fe8ebad638b159b1b0170d478760f46cd7433e1f mutation-vacuous: tools/pr/ci_predict.py:141 package guard dropped and own-directory-first both survive ci_predict --self-test

bus-nonce: 5007da42f3bbdc5906e8e33fe3bd03c5

## Block

Round 1 (first review). The body states two properties of the new resolver root as the fix: the importer's own directory is searched *after* `SEARCH` ("no edge SEARCH resolves moves") and *never* for a directory holding a tracked `__init__.py` ("a package's directory is not"). Both are carried by one added line, `tools/pr/ci_predict.py:141`:
`search = SEARCH if own in SEARCH or pkg in tracked else (*SEARCH, own)`. Neither property has a killing check in any gated test:

- M2, `or pkg in tracked` dropped: `python3 -I tools/pr/ci_predict.py --self-test` exits 0, `0 failed` (ev/mutants_ci_predict.txt). The PR's own domain harness reads the regression: `ci_predict_import_roots.py --base 0f18cf2491 --quiet` goes from `gained=645 lost=0 pkg_gained=0 stdlib_gained=0` (head) to `gained=705 lost=0 pkg_gained=60 stdlib_gained=60` (ev/import_roots_M2.txt): 60 package modules' `from datetime import` drawn to the integration's datetime.py, i.e. false UNDER-SCOPED predictions on any custom_components diff.
- M3, `(*SEARCH, own)` -> `(own, *SEARCH)`: self-test exits 0, `0 failed` (ev/mutants_ci_predict_2.txt); the harness reads `lost=2` (`null_drive.py -> tests/replay.py`, `shape_power_kw.py -> tests/harness.py`, ev/import_roots_M3.txt).

The harness is a dev/ read-only instrument, listed only under harness_headers.py's inert_reads, so no CI lane runs it. The body's diff-mutant run ("every survivor left is one of these") is right for mutant_run's LINE_REVERT/CALL_DEL operators, which never draw these two edits, so its survivor list does not cover them. Repair: give `import_arm_self_test` a package directory (a tracked `pkg/__init__.py` with a `pkg/datetime.py` and a `from datetime import x` importer: no edge) and a sibling that shadows a `tests/` module (the SEARCH edge kept), each failing under M2 and M3 respectively.

## Findings

- No D12 axis is reached: the diff touches no `custom_components/**` or `www/**` file (tools/, dev/, tests/closures.json only); vacuous_probe reads 0 changed production files. Carry: dismissed: no production path in the diff, D12 not reached

## Evidence

- RESULT head: `ci_predict self-test: 0 failed` rc=0 (ev/cipredict_selftest_head.txt); `bash tools/pr/prepr.sh --self-test` `605 passed, 0 failed` rc=0 (ev/prepr_selftest_head.txt); `bus self-test: 261 checks, 0 failed` rc=0 (ev/bus_selftest_head.txt). All three body figures re-derived.
- RESULT mutants on ci_predict.py (ev/mut_driver.py, one edit each, self-test rc): M1 own root removed (`search = SEARCH`) killed, 10 FAIL; M2 package guard dropped SURVIVED; M3 own directory first SURVIVED; M4 `(script, f) in imported` dropped (line 304) killed, 3 FAIL; M5 base label `INERT READS` + pairs.add killed, 9 FAIL (matches the body's 9); M6 `scripts.add` dropped killed, 1 FAIL; M7 INERT_EXCEPT repair guard `if False` killed, 1 FAIL; M8 from-import spellings back to SEARCH killed, 3 FAIL.
- RESULT bus.sh mutant `sentinel_tok=R10-LIVE-X`: `261 checks, 3 failed`, the premise row and the CARRY-LANDED-SENTINEL row among them (ev/bus_selftest_M9_sentinel.txt); the third, `a dead holder's lock is taken over and released (P354)`, is a lock row that failed while a second self-test ran concurrently on this machine, not the mutant's. Body's `2 failed` holds for the mutant's own rows.
- RESULT prepr.sh mutant (tips guard line 1552 deleted): 12 FAIL rows, the tip row reading `got 0::0, wanted 0:late:1`, matching the body's 12 (ev/prepr_selftest_M10_tips.txt, captured while its last arms ran).
- vacuous_probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt). Its rules read production files only, which is why the two survivors above were found by hand.
- Domain harness at head: `RESULT files=2278 gained=645 lost=0 pkg_gained=0 stdlib_gained=0`; the body says files=2276; edge counts agree.
- Not re-run: ancestry_tip_runs.py's network figures (tip_gap_s=26980, 4637 s on fc11b95d8a) and the 15-head history replay; figures not re-derived.
- CI: `merge_train.py classify fe8ebad638b159b1b0170d478760f46cd7433e1f --pr 4111` -> `GREEN fe8ebad638b159b1b0170d478760f46cd7433e1f pending: none red: none` (ev/classify.txt); live PR head read by REST is fe8ebad638b159b1b0170d478760f46cd7433e1f. No red, so no `## Red checks` answer owed.
- Merge: `git merge-tree --write-tree origin/main fe8ebad638b159b1b0170d478760f46cd7433e1f` exit 0, no conflict.
- Role contract current: `git diff <merge-base>...origin/main -- dev/governance/roles/` empty. VERSION, manifest and notes heading untouched (not in the diff). No claim or golden file in the diff.
- review_packet render refused `head-ready` (classify via GraphQL unreadable at render); classify run directly reads GREEN as above.
