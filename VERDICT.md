Fix review: merge 2abb731b8e4e67a5020c4ada0ba21328d3966ff2

bus-nonce: b435d625705c41f1be6be05b15de99e5

Round 1 (first review; no `--reviewed-head`). Test-only PR: no `custom_components/` or `www/` line changes, so the kernels rule and the D12 combination matrix are not reached.

## Findings

none

## Evidence

- RESULT mutation proof at the head (`ev/mutants_head_features_actuation.txt`, own spec `ev/spec.json`, cmd `env PYTHONPATH=tests/hastub python3 tests/features_actuation.py`): SURVIVED NULL; KILLED L1497_CMP_BOUND, L1513_CMP_BOUND, L1550_CMP_BOUND, L1559_CMP_BOUND.
- RESULT kill reasons (`ev/mutant_fail_reasons.txt`): each of the three new-check mutants fails exactly 1 of 108 checks, the PR's own new check for that boundary (`_leased` -> lease check; `_differs` -> tolerance check; `hold` echo window -> echo check), for the reason the body states.
- RESULT null control at the merge base 3f27f27d60 (`ev/mutants_base_features_actuation.txt`): all four mutants and NULL SURVIVED; no pinned test passes with the fix reverted, since the checks are absent at the base.
- RESULT drained pin `hold CMP_BOUND 3e7023db` (`ev/mutants_head_guard_pins.txt`): `tests/guard_pins.py` KILLED L1559_CMP_BOUND, NULL survived, the other three survive guard_pins (their pins are features_actuation's, matching the ledger rows).
- RESULT vacuous probe (`ev/vacuous_probe.txt`): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- RESULT figures re-derived (`ev/unpinned_counts.txt`): pump_arbiter.py UNPINNED CMP_BOUND 4 at base -> 0 at head; every other LISTED operator 0 at both ends. Survivor rows for pump_arbiter.py in `tests/mutation_survivors.json`: 1 at base -> 0 at head (`ev/static_checks.txt`). Kill rate 4/4 matches.
- RESULT `VERSION`, manifest, `RELEASE_NOTES.md`, `tests/golden`, `tests/structure_budgets.json`, `tests/closures.json`: untouched three-dot. `tests/structure.py`: STRUCTURE RATCHET PASSED.
- RESULT claim files: three-dot diff over `tests/golden` is empty (byte-identical to the merge base). `env_drift.py --all` prints a RECORD PR CLAIMS warning because it compares the checkout with current origin/main, which has since added a claim (two-dot); `git merge-tree --write-tree origin/main <head>` exits 0 (tree ca842e1ed9), so the merge keeps main's claim. Behind main, merges cleanly: no block.
- RESULT CI (`ev/classify.txt`): `merge_train.py classify` -> `GREEN 2abb731b8e4e67a5020c4ada0ba21328d3966ff2 pending: none red: none`, rc=0. The body's `## Red checks` entries answer a cancelled earlier run; none is red at this head.
- RESULT head: PR #4126 head read via REST = 2abb731b8e4e67a5020c4ada0ba21328d3966ff2, the head measured. review_packet's head-ready refusal was a GraphQL 403 from this session, not a head problem.
- RESULT carry: the body's one Friction item carries to R11-MUTATION-SURVIVOR-ROUTING, which carry_audit reports resolved on origin/handoff/audit-r11-roster.
- RESULT architecture: added lines are a test span homed in `tests/features_actuation.py` using the shared `plants` fixtures; no production formula re-implemented.
