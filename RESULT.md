head=86a1a3054b96dc21b381faa8eed9b2cb17489507
main=0e6d4a5b3dc46736cc1c44fd2aa97953acb7012c
backtest rc=0 seconds=89
features_plan rc=1 seconds=918

Commands run: tests/backtest.py whole (rc=0); tests/features_plan.py whole to its last line (rc=1, 6 of 570 FEATURE CHECKS FAILED). Run with PYTHONPATH=tests/hastub under venv-ci (CI requirements, hash-pinned).

FAIL lines of features_plan.py, each with the 3 lines after it (shown behind '    | '):
    |   FAIL combi: the committed build ships where the store under its own flux holds what the last round's plan held, with no step under the floor but a charge's last; refused (the slack taken away), the last round's plan ships, as it does with no ChargeRuns  [under the floor: committed 2, last round 2]
    |   ok   a suppression takes a committed charge whole or leaves it whole: the charge it would cut before its tail stays (no lone step under the floor), the one it covers goes, and the steps outside any charge stay suppressed; on a solve that plans no runs the mask is returned as it is, which leaves the tail alone (the control)
    |   ok   the store program's grid is 0.25 K, its COP table 1 K and its margin 0.02 K, and the commit's and the combi exchange's tolerances are the planners' 0.05 K (design choices, pinned by value)
    |   ok   the acceptance's floor clause passes a walk exactly the tolerance under the floor and refuses the next float down
    | -
    |   FAIL combi: the committed build ships where its store falls exactly the slack further under the requirement than the plan the rounds settled on, and that plan ships where the slack is a float short  [(True, True, True, False, True, True); committed 0.6882573482845302 round 0.0024832385609698804 slack 0.6857741097235603; committed 0.8379191809927917 round 0.005065182045186134 slack 0.8328539989476055]
    |   ok   the store program keeps a charge that ends exactly on its charge bound (the ceiling less the margin, plus the tolerance) in its cell: on 5-minute steps a floor-level charge onto step 0's bound starts the plan at step 0, where the fill to the ceiling sits under the floor; a ceiling one float lower moves the start off step 0
    |   ok   the store program's ceiling is the higher of the maximum and the uncommitted plan's own walk: a plan charging steps 0-2 at the run power past a 55 degC maximum ships exactly that plan
    |   ok   commit_charges ships the plan given, unwalked and with the store program unasked, for a store with no capacity and for a plan that charges nowhere; the same rig with a plan that charges walks it and asks
    | -
    |   FAIL combi store at 0 C: the published plan is the candidate least under its hot-water requirement (null: unpriced, the hold candidate further under it ships)  [calls [8.087, 9.354, 9.759, 11.295, 10.842] published [10.84215619128365] unpriced [15.962439319097975]]
    |   ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (separate store, no buffer)
    |   ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (separate store, 750 l buffer behind a valve)
    |   ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (combi enabled, no buffer)
    | -
    |   FAIL the solved plan charges the tank and the combi store up to the outlet and no further; null: none entered, past it  [{('pump outlet 55 C', 55.0): 54.999999039666434, ('pump outlet 55 C', None): 55.916415728445074, ('pump outlet 55 C, combi', 55.0): 55.0, ('pump outlet 55 C, combi', None): 55.0}]
    |   ok   D2-s1-04: the coil cell's solve re-plans hot water at the bounded credit, no pass skipped
    |   ok   D2-s2-04: the ceiling repair cuts a refusing step to the power that just fills the tank to the outlet
    | 
    | -
    |   FAIL the cap repair's work is bounded in counts, no clock: a slow house, 250 L over two price dips, takes under 80 hot-water builds and 220 000 tank steps; it took 106 and 647 000  [{'builds': 38, 'steps': 71871, 'searches': 28, 'evals': 1245}]
    |   ok   the best of a cap repair's rounds ships: that house's hot water stays served, which its last round misses
    |   ok   reuse and the tank walk that ends at the first shortfall change the work alone: the same purchases for each greedy pass, the same plan and value to the last bit
    |   ok   a serving arm's plan with late heat gets one round where no ceiling was lowered, and the better ships; none for another plan, one already off, or after a round; an ordinary plan's lowered ceiling ships its last round
    | -
    |   FAIL starts side by side ship the plan of one after the other and spend the same of the work limit, where starts ran twice and where one turned behind another  [evaluations 558 558, twice set(), turned [5]]
    | 
    | -- Zone groups: the comfort figures a group stores (R12-NZONE-SOLVER)
    |   ok   a group's own figures take the rules of economy, an open window, away and a holiday; the group that stores none is the house in each (null)

Not read here: the red-history walk of the body lint (boxlint.sh, UNCHECKED); nothing in this result depends on it.
Note: the local origin/main ref reads 0e6d4a5b3dc46736cc1c44fd2aa97953acb7012c, not 4c8394524d74a8aa1228baface554ea3921ca99e as the brief names; the fetch of main did not move it. The run used the pinned head 86a1a305, so this does not change the result. The main= line above is that local ref.

VERDICT: FAIL
