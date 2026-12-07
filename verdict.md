Fix review: merge 1c1655cbbaff6d22ff0060eb4c4bdbb8a6597b71

bus-nonce: 1e5552c8bf857ffd09bd30d8b2e0294e

## Evidence

- Round 1 (first review, full scope). Head reviewed is 1c1655cbbaff6d22ff0060eb4c4bdbb8a6597b71, equal to the PR's live head (REST pulls/4161). The roles directory is current: the diff from the merge base to origin/main under dev/governance/roles/ is empty.
- RESULT mutation proof: each mutant was hand-applied at the head. The NULL control passes (`ALL 509 FEATURE CHECKS (surface) PASSED`). narrative.py:142 CMP_BOUND fails the price-list check, which raises IndexError on the short-price rows; its null row is unchanged. narrative.py:195 CMP_BOUND fails the noise-floor check, where all three D12 rows (space only, hot water only, both) drop the 0.05 kWh reason. Each fails for the reason the fix states (ev/mutants.txt). The base has no such checks, so neither pin passes with the tests reverted.
- RESULT vacuous probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous-probe.txt).
- RESULT figures: narrative.py UNPINNED CMP_BOUND is 2 at merge base e273fc9d0d and 0 at the head. BOOLOP, CLAMP_DROP, GUARD_OFF and RETURN_DEL are 0 at the head. `mutation_table.py --normalize` leaves git status empty. closure select prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out.`. Also `STRUCTURE RATCHET PASSED` and `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- RESULT ledger: both killed_by entries name tests/features_surface.py and the exact source lines (142, 195), and the hand-applied mutants confirm both. No other instrument moves.
- RESULT D12: the diff makes no custom_components/ or www/ change. The DHW axis the checks reach is enumerated (space only, DHW only, both) and every row is asserted. Goldens, VERSION, manifest and RELEASE_NOTES are untouched.
- RESULT kernels: no solve is touched (narrative.build is pure arithmetic), so a --kernels run is not owed.
- RESULT merge: `git merge-tree --write-tree origin/main 1c1655cbbaff6d22ff0060eb4c4bdbb8a6597b71` exits 0, so there is no conflict.
- RESULT CI: `GREEN 1c1655cbbaff6d22ff0060eb4c4bdbb8a6597b71 pending: none red: none` (classify rc 0, ev/classify-1.txt). The only failing run is tests / nightly-status, which is not in the owed-reds set, so no answer is owed.
- Note: stale-body: the body's Head section quotes 093b947e4d and merge base 3f0c3c8393, but the current merge base is e273fc9d0d. narrative.py and the measured figures re-derive the same at e273fc9d0d. Carry: dismissed: evidence, not a finding

## Findings

none
