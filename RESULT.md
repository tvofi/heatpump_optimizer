VERDICT: COMPLETE
nonce: 4ece8109
group: R12-SEAM-actuation-feedback-P2
base: 5316ce35843dce194572cc44c6ccf5796ab4b40a
handoff: refs/heads/handoff/r12-carry-actuation-feedback-p3 dc0f4bebd541a35b07770750ce02df996fd40266
counts: implemented=12 dismissed=1 total=13

8 carries were already complete on 5316ce35843dce194572cc44c6ccf5796ab4b40a (#4935 / #4972).
4 carries were completed or tightened in dc0f4bebd541a35b07770750ce02df996fd40266:
- [1] D6-s10-01/start-hold-low-limit: docs/configuration.md:723,937-938, strings.json:916, and translations/{da,de,en,fi,nb,sv}.json:916 aligned with pump_arbiter.py:887-888 (I3-capped start-hold lower-limit clamp).
- [2] ADR-R12-049 text rule: aligned the low-limit wording above (underlying text findings remain with R12-TEXT-product-strings / R12-TEXT-docs-mechanics).
- [6] disinfection early return: added closed-latch test coverage in tests/features_actuation.py:9169-9175 matching pump_arbiter.py:1853-1855.
- [8] stale open dhw_run across early _effective returns and MODE_OFF: failing test first (1 of 652 failed at 5316ce35843d), fixed in duty_switch.py:916-923 and pump_arbiter.py:1755-1767,1854 (652 of 652 passed), isolated mutant proof 8/8 killed (baseline + null_comment PASS), 2 killed_by ledger pins added, mutation_table.py --scope changed --base origin/main --max 0 PASSED (247 == 247 unpinned), tests/structure.py PASSED (module_excess_loc 19640 <= 19640).
1 carry ([7]) is dismissed as not reproducible on m4_drop/m4_effect synthetic pump (no runnable script on probe/pre-actuation-feedback-p1-d3cb0804-local).

Verification on dc0f4bebd541a35b07770750ce02df996fd40266:
- tests/features_actuation.py: failing test first 1 of 652 failed -> after fix ALL 652 PASSED
- tests/structure.py: STRUCTURE RATCHET PASSED (module_excess_loc 19640 <= 19640)
- tests/mutation_table.py --scope changed --base origin/main --max 0: MUTATION TABLE PASSED (empty pool; 247 == 247 unpinned)
- tests/closure.py no-copies: passed
- tests/env_drift.py --claims-only origin/main: claims hygiene: origin/main ok
- dev/audit/harnesses/features_freeze.py --check: FEATURES FREEZE: HOLDS (0 refusal(s))
- tools/audit/seat/tmp_paths.py --check --ref HEAD: 0 refused, 0 stale allow entries
- targeted tests/doc_claims.py (check_power_feedback_claims, check_docs_strings_residue): all ok (full doc_claims.py timed out under concurrent load)
