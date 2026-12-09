Fix review: merge e509bcf992cd8d9452d8d2c670764fd375620256

bus-nonce: 6f2040124478b67f07ae667e7428bd73

## Round

First round at this head (review scope full, no earlier reviewed head).

## Notes

Note: body-head: `## Head` names 0a0ba542fd as the commit and 0f62c9d2cc as the merge base the figures were taken at, while this head's merge base with origin/main is 11409a606b. The production tree is unchanged between them (no `custom_components`/`www` diff), and the probe re-derives byte-for-byte at this head, so it is paperwork only.

## Findings

- Residual: the coordinator `summer_negative/coord_all_features` cell keeps a DHW multi-start seed-set gap of 0.242862 at main (body's `race.py` figure, not re-derived here). The body leaves it pending owner confirmation of whether ruling option (B) covers it, which is the pending-ruling exception to fixer.md's own-group rule, so it is not `carry-missing: own-group`. Carry: R11-D0-SOLVER-BASINS

## Evidence

- RESULT classify: `GREEN e509bcf992cd8d9452d8d2c670764fd375620256 pending: none red: none` (rc 0, ev/classify.txt).
- RESULT merge: `git merge-tree --write-tree origin/main e509bcf992` rc 0, tree cc3f0b38e4; `LEDGER-MERGE: resolved tests/closures.json` (inert-read set merge). No conflict.
- RESULT mutation proof: n/a. The diff adds no production line (`NO-PRODUCTION-DIFF` against the merge base), so there are no mutants. Round vacuous probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT D12: no `custom_components/**` or `www/**` diff, so no D12 axis is reached and no matrix is owed. The kernel sweep is not owed either.
- RESULT finder harness re-derived: `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_d0_solver_basins.py probe winter_typical winter_moderate flat` at this head (Haswell pinned, venv-ci): winter_typical prod 88.534453, refrank0.35 87.776365 d=-0.758088; winter_moderate prod 107.087218, refrank0.2 106.856303 d=-0.230915; flat null control ref +0.118517, refrank0.35 +0.788750, refrank0.2 +0.778663. Every one equals the body (ev/probe_head.txt).
- Probe observation: on flat, `guessdeep` refines 0.173058 below the shipped plan (winter_typical: 0.017428 below). The body's flat null control names only the thermostat-anchored seeds (`ref`, `refrank*`), and these hold. The guess-energy deep seed is not a thermostat seed and is not part of the claim.
- RESULT cheap checks at this head (ev/cheap_checks.txt): `closure.py select` gives `MODE: SCOPED -- 2 script(s) run, 38 scoped out`; doc_claims `ALL 461 checks PASSED`; entities `ALL 2926 ENTITY CHECKS PASSED`; structure `STRUCTURE RATCHET PASSED`. These equal the body's figures.
- RESULT step 4/5: no golden or claim file is touched (0 paths under tests/golden). VERSION, the manifest and RELEASE_NOTES.md are untouched.
- RESULT step 14: the only moved number is one `tests/closures.json` inert-read entry, for the new harness file, which earns it (the classification CLAUDE.md requires of a new tracked file). No budget moves.
- Red checks: the head's only failing check-run is `tests / nightly-status`, which is not in `merge_train.py owed-reds`, so it is owed no answer here.
- Not re-derived (I take them on the body; CI-heavy or outside this seat's time): the replay `cpu_ratio` figures (629.494, 633.4072, 858.1635, 642.5624), the `screen`/`conv` lines taken at b326cbcf0e, the four-kernel features_block flat-fee null control, and the `race.py` cells. They are paperwork-class figures behind dispositions under the orchestrator's ruling (mandate 6893738184), not code this diff ships.
- seat_comms: init, heartbeat and inbox ran; no commands were received.
