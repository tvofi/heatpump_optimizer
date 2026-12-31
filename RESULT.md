# land-r13-p3-survivor-tests

VERDICT: two items left to land; the rest is on main or pins code main no longer has.

Commit: fc0f6f26418091b4876c8c7273fa6a7b887d2cc1 on handoff-wip/r13-p3-survivor-tests, over main d031a145ef.
Source: handoff/r12-pr4958-p3-complete at ea8d5d2ec52. No production change, no budget file change, no ledger file added. No pull request opened.

| test | mutant or fault | kept | why |
|---|---|---|---|
| guard_pins: fake services skip unavailable targets (#3800), with the harness.py skip | harness.py without the skip | yes | 1 of 1205 guard pins fails on main's harness; 1205/1205 pass with the skip |
| structure.py swap A | PR-local row: `revs = [base]` -> `[line]` | yes | only swap A fails; the 97 earlier checks pass |
| structure.py swap D1 | repair arm: `lowest(key, [base])` -> `[upstream]` | yes | only swap D1 fails |
| structure.py swap D2 | repair arm: `lowest(key, [base])` -> `[line]` | yes | only swap D2 fails |
| structure.py swap E | raise check: `base_table[key]` -> `line_table.get(key, base_table[key])` | yes | only swap E fails |
| features_inputs: external_heat section | external_heat.py survivors | no | main has the section, same check names |
| features_inputs: R12-SURV-b3-inputs | inputs.py age and unit guards | no | main has the section |
| features_model: thermal_model and R12-SURV-b3-accuracy sections | thermal_model.py, accuracy.py | no | main has both sections |
| features_plan, features_dhw, features_cycle additions | as above | no | the merge conflicts hold main's additions only |
| features_surface: _wood_share_vec variant | valve_store.py | no | main merged _wood_share_vec into wood_share and tests that |
| guard_pins: _r12_p3_survivor_pins, 8 mutants | 8 survivors | no | main has the function; the branch's night half-width value (0.6033) is stale against main's (0.5975) |
| block_duty: exact length limit | boost.py `_expire_one` CMP_BOUND 78bb1ce3 | no | main's ledger names features_actuation.py; rerun with `>=`: 1 of 740 fails (#4481 control) |
| config_flow_steps: batch_b_survivor_checks | 0591842e, 559948e7, a19377ba | no | main's ledger names a killer for each (typing_ruler.py, config_flow_steps.py); not rerun |
| ledger: 207 of the branch's 215 added records | - | no | already on main |
| ledger: the other 8 records (5 kills, 3 equivalent) | - | no | anchor not live on main, or main records the site under its own anchor |
| r11 mutant spec refresh, delivery row 4958 | not tests | no | not examined for landing |

Gate: `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=<merge base> ./tests/run.sh`: rc 0, 37 test scripts passed, 10 scoped out (not a full gate).

For the orchestrator:
- #3800 is open, and wave-r13-groups.json lists "test ids #3800 ... unbuilt and moved here" in another group. That group should know this commit adds the skip.
- The raise check reading the number at main's tip survives all 101 self-check cases, the four new ones included. Whether that change can differ in a reachable case was not checked. Carry: dismissed: not examined here

Not run: mutation_table.py (no production line changed), prepr.sh, the 10 scoped-out scripts.
