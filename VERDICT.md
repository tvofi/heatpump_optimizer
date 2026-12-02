Fix review: merge d6a87ee25dbe010505f1c11ac57ae22fec0b46fa
bus-nonce: cdc0c24c7acef99dcc137362f57eff6c

Round 1 (first review), full scope: three-dot diff against merge base e7c66fb4a4 (record, bugclasses.json `_rca` entry and `N-structure-blind` rca id, delivery row). No code, test or harness change.

RESULT: roles current: `git diff merge-base...origin/main -- dev/governance/roles/` moves only fixer.md, no step this review applies.
RESULT: step 1 n/a: no production line; mutation lane green, nothing to draw.
RESULT: defect-root-cause.md four parts present: named cause (units keyed on a filename suffix and a bound name), process state (c) with the barriers quoted as run and passing, cost test with numbers, two countermeasures proposed with rungs, fail/pass runs, null and 20-head shadow.
RESULT: re-derived: `budget_raise_gate.py` SUFFIX = "_budgets.json"; features_freeze.py docstring "A copy is the same name bound by the same text"; 7a33d92149 raises max_units 4500 -> 4513; cap_raise.py aa8f3a2fe3..d2f8c28c37 rc 1 "s8 holds 4502 units in 51 files"; origin/main..head rc 0 "none"; renamed_copies.py RC_FAMILY=5: 58c20e89d3 REFUSED (16) rc 1, ebcf9e0d1a HOLDS (0), origin/main HOLDS (0); RC_FAMILY=1 at origin/main REFUSED (40), matching section 5.
RESULT: cost arithmetic re-derived: 19 tags v10.0.0..v10.1.14 inclusive; (223+50)/2 = 137 min, (49+20)/2 = 35 min, 4/19 = 0.21, 0.053 x 172 = 9.1 min.
RESULT: fold_ledger.py check at head: 0 violation(s), 186 rca entries; bugclasses.json parses.
RESULT: step 5: VERSION, manifest, RELEASE_NOTES.md, tests/golden untouched.
RESULT: step 13: `git merge-tree --write-tree origin/main d6a87ee25d` exit 0.
RESULT: step 14: the only moved number is the rca count 185 -> 186, earned by the new record entry.
RESULT: step 11: one red, `tests / nightly-status` ("NIGHTLY FAILED: slow failed last night"), a report of the nightly lane, which gate.py treats as non-blocking; not caused by this diff.

Note: paperwork: the body's `## Red checks` reads none while `tests / nightly-status` is red at the head (unrelated nightly report).
Note: figure: the record states `RC_FAMILY` (5) as the family threshold, but the prototype renamed_copies.py defaults RC_FAMILY to 1; its quoted 16 reproduces only with RC_FAMILY=5 set. A build should default 5 or the record should name the env setting.
Note: harness: cap_raise.py and renamed_copies.py are the root-cause seat's own out-of-tree prototypes (~/hpo-orch/r10s6/r11/proto/metric-gamed/), not a finder's harness; they land only through the round-end triage of P-R11-METRIC-GAMED under the tooling freeze.
