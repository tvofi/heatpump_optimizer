head=2d960d090165f03f968d9f9980b2b1939ec28733
target=2d960d090165f03f968d9f9980b2b1939ec28733
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
merged-tree=082f4f37315683cf57bd33546a11150ebfe767ca
part=a
run_sh rc=1 seconds=952
structure rc=0 seconds=138
class_ratchet rc=0 seconds=89
policy_lint rc=0 seconds=80
briefs rc=0 seconds=146
closure_no_copies rc=0 seconds=12
stress_rerun NOT RUN (gate lease not taken; flock-wrap refused: ciproxy holds no lease)
VERDICT: FAIL -- run.sh rc=1: stress.py failed 4 of 136 checks (951s). The alone re-run was NOT RUN, so the rule that the second run counts was not met.
MODE: SCOPED -- 43 script(s) run, 1 scoped out. SHARD: 1/6. The scoped-out tests/layout.py is inherited scope, not a failure.
Run note: tests/golden.py skipped by GOLDEN_MODE=drift (inherited behaviour). Box note: homeassistant is not installed; PYTHONPATH=tests/hastub used for every step.

FAIL lines of run_sh.log with the 3 lines after each:
    |   FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 263.0x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 269.2x over 3 re-solves (min 259.0x, max 310.3x); winter/tariff+pv+cycle at 250.9x its reference vs its own budget 212.0x (recorded 70.7x x 3); confirmed at median 258.4x over 3 re-solves (min 252.5x, max 261.0x)]
    |   ok   no scenario got dramatically cheaper without a re-record
    |   no scenario in the kernel doubt band
    |   ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
    |
    |   FAIL the production-call check covers at least 15 of 20 families  [14 covered; re-planned: shoulder/cycle, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
    |   warm production calls: 14 of 20 family members judged; re-planned: ['shoulder/cycle', 'winter/pv+cycle', 'winter/tariff', 'winter/tariff+cycle', 'winter/tariff+pv', 'winter/tariff+pv+cycle']; new on this branch: []
    |   ok   the warm production-call meter counted every scenario on both trees
    |   ok   no warm scenario's production calls grew past what its work counts vouch for
    |
    |   FAIL the warm production-call check covers at least 15 of 20 families  [14 covered; re-planned: shoulder/cycle, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
    |   ok   no warm scenario's solver evaluations grew past SCENARIO_WORK_FACTOR
    |   ok   no warm scenario's simulate steps grew past SCENARIO_WORK_FACTOR
    |   FAIL the warm solver-work check covers at least 15 of 20 families  [14 covered; re-planned: shoulder/cycle (objective 14.53655258 here vs 14.69552916 at the baseline; 1584 evaluations vs 1528), winter/pv+cycle (objective 91.06301234 here vs 91.20365716 at the baseline; 2550 evaluations vs 2322), winter/tariff (objective 154.3028441 here vs 154.8503271 at the baseline; 2256 evaluations vs 1856), winter/tariff+cycle (objective 153.0545891 here vs 155.2058754 at the baseline; 2622 evaluations vs 1884), winter/tariff+pv (objective 154.3028441 here vs 154.8503271 at the baseline; 2256 evaluations vs 1856), winter/tariff+pv+cycle (objective 153.0545891 here vs 155.2058754 at the baseline; 2622 evaluations vs 1884)]
    |
    |   FAIL the warm solver-work check covers at least 15 of 20 families  [14 covered; re-planned: shoulder/cycle (objective 14.53655258 here vs 14.69552916 at the baseline; 1584 evaluations vs 1528), winter/pv+cycle (objective 91.06301234 here vs 91.20365716 at the baseline; 2550 evaluations vs 2322), winter/tariff (objective 154.3028441 here vs 154.8503271 at the baseline; 2256 evaluations vs 1856), winter/tariff+cycle (objective 153.0545891 here vs 155.2058754 at the baseline; 2622 evaluations vs 1884), winter/tariff+pv (objective 154.3028441 here vs 154.8503271 at the baseline; 2256 evaluations vs 1856), winter/tariff+pv+cycle (objective 153.0545891 here vs 155.2058754 at the baseline; 2622 evaluations vs 1884)]
    |   ok   the solver-work check still covers most of the sweep
    |   ok   the solver-work floor is a literal, not an environment override
    |   ok   the room history at 32 rooms by 672 rows stores under 0.5 MB at indent 2 and holds under 8 MB
    |

Last 40 lines of run_sh.log:
    |   ok   a wider price spread yields a larger saving
    |   ok   a higher comfort weight is warmer, across the documented range
    |   ok   a higher comfort weight saves less, across the documented range
    |   ok   the README's comfort-weight table still holds
    |   ok   solver noise under an economically nil perturbation stays small
    |   ok   a capacity tariff lowers the projected peak
    |   ok   and does not wreck comfort doing it
    |   ok   a cycling cost reduces compressor starts
    |   ok   PV surplus is self-consumed
    |   ok   a more efficient heat pump is never worse, and is better somewhere
    |   ok   a leakier, larger house costs more to heat
    | 
    | -- Edge conditions
    |   ok   all 17 edge conditions produce a sound plan
    |   ok   an undersized pump runs flat out rather than giving up
    |   ok   negative prices are exploited rather than ignored
    |   ok   the baseline scenario plans electric hot water inside the 2 h horizon
    |   ok   an external heat source suppresses electric hot water
    |   ok   suppression lowers total electric DHW energy, not just moves it
    | 
    | 4 of 136 STRESS CHECKS FAILED
    | >>> FAILED: python3 tests/stress.py
    | 
    | SKIP: tests/harness_headers.py (fast shard 5/6 runs it)
    | 
    | ########## wall clock ##########
    |      951s  python3 tests/stress.py
    |      951s  TOTAL (3 lane(s))
    | 
    | ########## NOT RUN: scoped out of this gate ##########
    |   tests/layout.py          did NOT run -- no changed file is in its measured closure (closure: 3 files)
    | 
    |   Each line above is a claim that no file changed by this branch is in
    |   that script's MEASURED closure (tests/closures.json, recorded by
    |   tests/derive_closures.sh from real instrumented runs). The claim is
    |   re-checked in full: every push to main touching production runs this
    |   suite unscoped, so a closure that is wrong turns main red at that push.
    |   Run everything here and now with: GATE_SCOPE=full ./tests/run.sh
    | 
    | 1 TEST SCRIPT(S) FAILED

Full logs are beside this file in logs/ (gzipped, host paths replaced).
