head=f81b7b73a27b741617854ef65948b04b121e0ff2
target=HEAD
main=c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
merged-tree=442af5b9ef73bb7a4384deac6dd8429ce4b595e6
run.sh rc=1 MODE: SCOPED -- 39 script(s) run, 5 scoped out.
selftests rc=0 launch policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants unread
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

owed-reds rc=0 (record only)
stress.py run alone under the gate lease: rc=1 (inside run.sh, in its alone-on-the-box stage: rc=1)
main was already an ancestor of head: the merge was a no-op, so the merged tree is the head tree.
Replay notes: the self-tests ran in a second worktree of the same merged commit so their writes could not race run.sh, one RUNNER_TEMP, launch first, GitHub tokens unset as in CI. They overlapped the first 43 minutes of run.sh (03:13 to 03:55 UTC). stress.py and harness_headers.py started after the self-tests had finished.
Causes below are quoted from the logs; whether main carries any of these reds was not tested.

## run.sh failed scripts
```
[04:18:27] FAILED python3 tests/doc_claims.py (236s)
[04:45:31] FAILED python3 tests/stress.py (1140s)
[04:52:07] FAILED python3 tests/harness_headers.py (396s)
```

## doc_claims.py FAIL lines
```
FAIL no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)  [REFUSE custom_components/heatpump_optimizer/valve_store.py: long units 3 -> 4; new: "A refill coil's debit of ``coil_kw * scale`` from a wood tank, ..."; REFUSE scope total: long units 2250 -> 2251]
```

## harness_headers.py FAIL lines
```
FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py costs at most 50% of its CPU bound  [cpu=352.5s against 240s (50% of its 480s bound)]
```

## stress.py FAIL lines, run.sh run
```
FAIL every call-graph leaf of the simulation surface is metered, or reached only through metered seams (round-6 D9-02)  [unmetered leaf seams: _simulate_step_single, _simulate_step_two_zone (metered: simulate_dhw_step, simulate_step, simulate_trajectory_batch)]
FAIL every scenario's solve costs what it should, in CPU, for this machine  [shoulder/tariff+pv+cycle used 12093 ms of CPU = 412x the 29.3 ms reference measured beside it (budget 387x)]
FAIL no scenario exceeds its own recorded cost by the budget factor  [winter_mild/2z/dhw at 182.4x its reference vs its own budget 167.4x (recorded 55.8x x 3); confirmed at median 184.3x over 3 re-solves (min 180.2x, max 185.7x); winter/pv at 152.2x its reference vs its own budget 138.5x (recorded 46.2x x 3); confirmed at median 151.3x over 3 re-solves (min 150.2x, max 154.0x); light_new/winter at 56.8x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 57.4x over 3 re-solves (min 56.4x, max 58.4x)]
FAIL no scenario's simulate work grew on an unchanged plan (#1229)  [light_new/shoulder stepped the simulation 2482470 step-equivalents against the baseline's 1337190 = 1.86x, over the 1.80x factor, on an unchanged plan (objective 1131.655925); summer/1z/dhw stepped the simulation 434104 step-equivalents against the baseline's 210616 = 2.06x, over the 1.80x factor, on an unchanged plan (objective 6437.293437); summer/2z/dhw stepped the simulation 154936 step-equivalents against the baseline's 80440 = 1.93x, over the 1.80x factor, on an unchanged plan (objective 10599.64082); summer/2z/dhw/pin-off stepped the simulation 153400 step-equivalents against the baseline's 79672 = 1.93x, over the 1.80x factor, on an unchanged plan (objective 10599.64082); summer_negative/1z/dhw stepped the simulation 434634 step-equivalents against the baseline's 211146 = 2.06x, over the 1.80x factor, on an unchanged plan (objective 6436.521615); summer_negative/2z/dhw stepped the simulation 164778 step-equivalents against the baseline's 80970 = 2.04x, over the 1.80x factor, on an unchanged plan (objective 10598.869); this is the run-twice half of the localised cost check -- the evaluation count cannot see a kernel that is run twice without adding evaluations (round-5 D9-01 measured a doubled batched gradient at 1.0000x of the evaluation count and 1.9868x of this one)]
FAIL no scenario's production calls grew past what its work counts vouch for, on an unchanged plan (round 9)  [heavy_old/winter: 1945233 production calls against the baseline's 1439212 = 1.352x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +360564, thermal_model.py +146090, optimizer.py +402); light_new/shoulder: 1326879 production calls against the baseline's 629157 = 2.109x on work the counts vouch at 1.856x, over the 1.05x allowance (valve_store.py +253884); shoulder/cycle: 5323877 production calls against the baseline's 2983783 = 1.784x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1481372, thermal_model.py +859273, optimizer.py +765); summer/1z/dhw/fuse-cap: 367073 production calls against the baseline's 312618 = 1.174x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +34050, thermal_model.py +21128, optimizer.py +32); summer/1z/space: 119963 production calls against the baseline's 84521 = 1.419x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +21639, thermal_model.py +13798, const.py +5); summer/1z/space/valve: 230483 production calls against the baseline's 214501 = 1.075x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +10064, valve_store.py +5903, optimizer.py +10); summer/2z/space: 176839 production calls against the baseline's 107327 = 1.648x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +42074, thermal_model.py +27335, optimizer.py +98); summer/2z/space/valve-direct-slab: 490320 production calls against the baseline's 448883 = 1.092x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +27479, valve_store.py +13943, optimizer.py +10); summer/2z/space/wood-two-tank: 465598 production calls against the baseline's 433359 = 1.074x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +22376, valve_store.py +9848, optimizer.py +10); typical_slab/winter: 518263 production calls against the baseline's 454548 = 1.140x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +40986, thermal_model.py +23792, optimizer.py +40); winter/1z/space/pin-off: 169496 production calls against the baseline's 118932 = 1.425x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +32328, thermal_model.py +18231, const.py +5); winter/pv: 6184301 production calls against the baseline's 3448575 = 1.793x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1733429, thermal_model.py +1002521, optimizer.py +879); winter/pv+cycle: 9724444 production calls against the baseline's 5482094 = 1.774x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +2688548, thermal_model.py +1555552, optimizer.py +1309); winter/tariff: 6807082 production calls against the baseline's 3794356 = 1.794x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1910327, thermal_model.py +1101989, optimizer.py +959); winter/tariff+cycle: 7090160 production calls against the baseline's 4023269 = 1.762x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1943474, thermal_model.py +1123971, optimizer.py +974); winter/tariff+pv: 6807081 production calls against the baseline's 3794355 = 1.794x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1910327, thermal_model.py +1101989, optimizer.py +959); winter/tariff+pv+cycle: 7090159 production calls against the baseline's 4023268 = 1.762x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1943474, thermal_model.py +1123971, optimizer.py +974); interpreter work outside the named seams -- a per-row loop, an uncached property, a repeated pass -- moves no evaluation or simulate count and sits under the 3.0x CPU factor, so this is the only channel that sees it]
FAIL no warm scenario's production calls grew past what its work counts vouch for  [heavy_old/winter: 1983600 production calls against the baseline's 1462125 = 1.357x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +368628, thermal_model.py +153478, optimizer.py +409); light_new/shoulder: 1348402 production calls against the baseline's 685724 = 1.966x on work the counts vouch at 1.754x, over the 1.05x allowance (valve_store.py +258569); shoulder/cycle: 6099589 production calls against the baseline's 3396890 = 1.796x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1711307, thermal_model.py +991844, optimizer.py +869); summer/1z/dhw/fuse-cap: 372139 production calls against the baseline's 315484 = 1.180x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +35202, thermal_model.py +22180, optimizer.py +33); summer/1z/space: 125396 production calls against the baseline's 87760 = 1.429x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +22791, thermal_model.py +14845); summer/1z/space/valve: 239917 production calls against the baseline's 223085 = 1.075x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +10631, valve_store.py +6191, optimizer.py +10); summer/2z/space: 176799 production calls against the baseline's 107301 = 1.648x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +42074, thermal_model.py +27326, optimizer.py +98); summer/2z/space/valve-direct-slab: 490274 production calls against the baseline's 448851 = 1.092x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +27470, valve_store.py +13943, optimizer.py +10); summer/2z/space/wood-two-tank: 465535 production calls against the baseline's 433310 = 1.074x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +22367, valve_store.py +9848, optimizer.py +10); typical_slab/winter: 523279 production calls against the baseline's 457364 = 1.144x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +42138, thermal_model.py +24844, optimizer.py +41); winter/1z/space/pin-off: 174904 production calls against the baseline's 122146 = 1.432x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +33480, thermal_model.py +19278); winter/pv: 6351295 production calls against the baseline's 3537976 = 1.795x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1782059, thermal_model.py +1031467, optimizer.py +901); winter/pv+cycle: 9109368 production calls against the baseline's 5161146 = 1.765x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +2500595, thermal_model.py +1449467, optimizer.py +1224); winter/tariff: 6832549 production calls against the baseline's 3808597 = 1.794x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1916951, thermal_model.py +1106593, optimizer.py +962); winter/tariff+cycle: 7414575 production calls against the baseline's 4201043 = 1.765x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +2036330, thermal_model.py +1177719, optimizer.py +1016); winter/tariff+pv: 6832548 production calls against the baseline's 3808596 = 1.794x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1916951, thermal_model.py +1106593, optimizer.py +962); winter/tariff+pv+cycle: 7414574 production calls against the baseline's 4201042 = 1.765x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +2036330, thermal_model.py +1177719, optimizer.py +1016)]
FAIL no warm scenario's simulate steps grew past SCENARIO_WORK_FACTOR  [summer/1z/dhw stepped the simulation 434200 step-equivalents against the baseline's 210712 = 2.06x, over the 1.80x factor, on an unchanged plan (objective 6437.293437); summer/2z/dhw stepped the simulation 155032 step-equivalents against the baseline's 80536 = 1.93x, over the 1.80x factor, on an unchanged plan (objective 10599.64082); summer/2z/dhw/pin-off stepped the simulation 153496 step-equivalents against the baseline's 79768 = 1.92x, over the 1.80x factor, on an unchanged plan (objective 10599.64082)]
FAIL the sweep as a whole costs what it has always cost, relative to this machine  [153.8 s of solver CPU vs 1.6 s of reference CPU = 94.75x, over the 68.54x budget]
```

## stress.py FAIL lines, alone run
```
FAIL every call-graph leaf of the simulation surface is metered, or reached only through metered seams (round-6 D9-02)  [unmetered leaf seams: _simulate_step_single, _simulate_step_two_zone (metered: simulate_dhw_step, simulate_step, simulate_trajectory_batch)]
FAIL every scenario's solve costs what it should, in CPU, for this machine  [shoulder/tariff+pv+cycle used 15504 ms of CPU = 465x the 33.3 ms reference measured beside it (budget 387x)]
FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/2z/dhw at 158.7x its reference vs its own budget 157.5x (recorded 52.5x x 3); confirmed at median 157.7x over 3 re-solves (min 153.4x, max 185.7x); winter_mild/2z/space at 175.8x its reference vs its own budget 162.1x (recorded 54.0x x 3); confirmed at median 167.3x over 3 re-solves (min 164.4x, max 167.5x); winter_mild/2z/dhw at 203.8x its reference vs its own budget 167.4x (recorded 55.8x x 3); confirmed at median 210.8x over 3 re-solves (min 207.9x, max 216.4x); flat/2z/dhw at 171.3x its reference vs its own budget 161.1x (recorded 53.7x x 3); confirmed at median 173.3x over 3 re-solves (min 141.9x, max 184.0x); winter/pv at 183.2x its reference vs its own budget 138.5x (recorded 46.2x x 3); confirmed at median 159.0x over 3 re-solves (min 149.6x, max 186.1x); light_new/winter at 59.4x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 55.0x over 3 re-solves (min 53.3x, max 56.8x)]
FAIL no scenario's simulate work grew on an unchanged plan (#1229)  [light_new/shoulder stepped the simulation 2482470 step-equivalents against the baseline's 1337190 = 1.86x, over the 1.80x factor, on an unchanged plan (objective 1131.655925); summer/1z/dhw stepped the simulation 434104 step-equivalents against the baseline's 210616 = 2.06x, over the 1.80x factor, on an unchanged plan (objective 6437.293437); summer/2z/dhw stepped the simulation 154936 step-equivalents against the baseline's 80440 = 1.93x, over the 1.80x factor, on an unchanged plan (objective 10599.64082); summer/2z/dhw/pin-off stepped the simulation 153400 step-equivalents against the baseline's 79672 = 1.93x, over the 1.80x factor, on an unchanged plan (objective 10599.64082); summer_negative/1z/dhw stepped the simulation 434634 step-equivalents against the baseline's 211146 = 2.06x, over the 1.80x factor, on an unchanged plan (objective 6436.521615); summer_negative/2z/dhw stepped the simulation 164778 step-equivalents against the baseline's 80970 = 2.04x, over the 1.80x factor, on an unchanged plan (objective 10598.869); this is the run-twice half of the localised cost check -- the evaluation count cannot see a kernel that is run twice without adding evaluations (round-5 D9-01 measured a doubled batched gradient at 1.0000x of the evaluation count and 1.9868x of this one)]
FAIL no scenario's production calls grew past what its work counts vouch for, on an unchanged plan (round 9)  [heavy_old/winter: 1945233 production calls against the baseline's 1439212 = 1.352x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +360564, thermal_model.py +146090, optimizer.py +402); light_new/shoulder: 1326879 production calls against the baseline's 629157 = 2.109x on work the counts vouch at 1.856x, over the 1.05x allowance (valve_store.py +253884); shoulder/cycle: 5323877 production calls against the baseline's 2983783 = 1.784x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1481372, thermal_model.py +859273, optimizer.py +765); summer/1z/dhw/fuse-cap: 367073 production calls against the baseline's 312618 = 1.174x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +34050, thermal_model.py +21128, optimizer.py +32); summer/1z/space: 119963 production calls against the baseline's 84521 = 1.419x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +21639, thermal_model.py +13798, const.py +5); summer/1z/space/valve: 230483 production calls against the baseline's 214501 = 1.075x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +10064, valve_store.py +5903, optimizer.py +10); summer/2z/space: 176839 production calls against the baseline's 107327 = 1.648x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +42074, thermal_model.py +27335, optimizer.py +98); summer/2z/space/valve-direct-slab: 490320 production calls against the baseline's 448883 = 1.092x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +27479, valve_store.py +13943, optimizer.py +10); summer/2z/space/wood-two-tank: 465598 production calls against the baseline's 433359 = 1.074x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +22376, valve_store.py +9848, optimizer.py +10); typical_slab/winter: 518263 production calls against the baseline's 454548 = 1.140x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +40986, thermal_model.py +23792, optimizer.py +40); winter/1z/space/pin-off: 169496 production calls against the baseline's 118932 = 1.425x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +32328, thermal_model.py +18231, const.py +5); winter/pv: 6184301 production calls against the baseline's 3448575 = 1.793x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1733429, thermal_model.py +1002521, optimizer.py +879); winter/pv+cycle: 9724444 production calls against the baseline's 5482094 = 1.774x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +2688548, thermal_model.py +1555552, optimizer.py +1309); winter/tariff: 6807082 production calls against the baseline's 3794356 = 1.794x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1910327, thermal_model.py +1101989, optimizer.py +959); winter/tariff+cycle: 7090160 production calls against the baseline's 4023269 = 1.762x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1943474, thermal_model.py +1123971, optimizer.py +974); winter/tariff+pv: 6807081 production calls against the baseline's 3794355 = 1.794x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1910327, thermal_model.py +1101989, optimizer.py +959); winter/tariff+pv+cycle: 7090159 production calls against the baseline's 4023268 = 1.762x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1943474, thermal_model.py +1123971, optimizer.py +974); interpreter work outside the named seams -- a per-row loop, an uncached property, a repeated pass -- moves no evaluation or simulate count and sits under the 3.0x CPU factor, so this is the only channel that sees it]
FAIL no warm scenario's production calls grew past what its work counts vouch for  [heavy_old/winter: 1983600 production calls against the baseline's 1462125 = 1.357x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +368628, thermal_model.py +153478, optimizer.py +409); light_new/shoulder: 1348402 production calls against the baseline's 685724 = 1.966x on work the counts vouch at 1.754x, over the 1.05x allowance (valve_store.py +258569); shoulder/cycle: 6099589 production calls against the baseline's 3396890 = 1.796x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1711307, thermal_model.py +991844, optimizer.py +869); summer/1z/dhw/fuse-cap: 372139 production calls against the baseline's 315484 = 1.180x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +35202, thermal_model.py +22180, optimizer.py +33); summer/1z/space: 125396 production calls against the baseline's 87760 = 1.429x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +22791, thermal_model.py +14845); summer/1z/space/valve: 239917 production calls against the baseline's 223085 = 1.075x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +10631, valve_store.py +6191, optimizer.py +10); summer/2z/space: 176799 production calls against the baseline's 107301 = 1.648x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +42074, thermal_model.py +27326, optimizer.py +98); summer/2z/space/valve-direct-slab: 490274 production calls against the baseline's 448851 = 1.092x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +27470, valve_store.py +13943, optimizer.py +10); summer/2z/space/wood-two-tank: 465535 production calls against the baseline's 433310 = 1.074x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +22367, valve_store.py +9848, optimizer.py +10); typical_slab/winter: 523279 production calls against the baseline's 457364 = 1.144x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +42138, thermal_model.py +24844, optimizer.py +41); winter/1z/space/pin-off: 174904 production calls against the baseline's 122146 = 1.432x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +33480, thermal_model.py +19278); winter/pv: 6351295 production calls against the baseline's 3537976 = 1.795x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1782059, thermal_model.py +1031467, optimizer.py +901); winter/pv+cycle: 9109368 production calls against the baseline's 5161146 = 1.765x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +2500595, thermal_model.py +1449467, optimizer.py +1224); winter/tariff: 6832549 production calls against the baseline's 3808597 = 1.794x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1916951, thermal_model.py +1106593, optimizer.py +962); winter/tariff+cycle: 7414575 production calls against the baseline's 4201043 = 1.765x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +2036330, thermal_model.py +1177719, optimizer.py +1016); winter/tariff+pv: 6832548 production calls against the baseline's 3808596 = 1.794x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +1916951, thermal_model.py +1106593, optimizer.py +962); winter/tariff+pv+cycle: 7414574 production calls against the baseline's 4201042 = 1.765x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +2036330, thermal_model.py +1177719, optimizer.py +1016)]
FAIL no warm scenario's simulate steps grew past SCENARIO_WORK_FACTOR  [summer/1z/dhw stepped the simulation 434200 step-equivalents against the baseline's 210712 = 2.06x, over the 1.80x factor, on an unchanged plan (objective 6437.293437); summer/2z/dhw stepped the simulation 155032 step-equivalents against the baseline's 80536 = 1.93x, over the 1.80x factor, on an unchanged plan (objective 10599.64082); summer/2z/dhw/pin-off stepped the simulation 153496 step-equivalents against the baseline's 79768 = 1.92x, over the 1.80x factor, on an unchanged plan (objective 10599.64082)]
FAIL the sweep as a whole costs what it has always cost, relative to this machine  [188.9 s of solver CPU vs 2.0 s of reference CPU = 95.77x, over the 68.54x budget]
```

## run.log last 60 lines
```
########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
       6s  python3 tests/closure.py selftest
    1424s  python3 tests/features.py
     854s  python3 tests/features_plan.py
      62s  python3 tests/features_surface.py
      40s  python3 tests/features_inputs.py
      28s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1248s  python3 tests/entities.py
      17s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     236s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       0s  python3 tests/wood_advisor.py
      35s  python3 tests/config_flow_steps.py
       3s  python3 tests/assistant.py
     175s  python3 tests/cycle_lane.py
      34s  python3 tests/structure.py
      22s  python3 tests/typing_ruler.py
      10s  python3 tests/manual_plan.py
       0s  python3 tests/solar_alignment.py
      13s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     119s  python3 tests/finite_boundary.py
      57s  python3 tests/class_ratchet.py
      10s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     541s  python3 tests/env_drift.py --all c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
      77s  python3 tests/arch_score_head.py
     136s  python3 tests/validate.py
     102s  python3 tests/edge.py
     105s  python3 tests/backtest.py
     360s  python3 tests/boost_drift_replay.py
     394s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     182s  node tests/card.mjs
       6s  node tests/card_drift.mjs c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
    1140s  python3 tests/stress.py
     396s  python3 tests/harness_headers.py
    5943s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

3 TEST SCRIPT(S) FAILED

```

## stress-alone.log last 60 lines
```
  winter_extreme/1z/space            RSS peak   125.2 MiB, attributable   0.1 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   125.2 MiB, attributable   0.1 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   125.2 MiB, attributable   0.1 MiB, traced   2.2 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   125.2 MiB, attributable   0.1 MiB, traced   3.4 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   125.2 MiB, attributable   0.1 MiB, traced   1.7 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   125.2 MiB, attributable   0.1 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   125.2 MiB, attributable   0.1 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 39474 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.11 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  retained growth (summer/1z/space, one process, after 200 untraced + 180 traced solves): 90.2 B/solve over 60 solves; 2107.2 B/solve with 2048 B retained per optimize(); B4 199.5 B/solve; 470 optimize() calls
  ok   the retention arm's perturbation lands: 2048 B retained per solve reads over B4
  ok   the retention arm solved in one process: every warm-up, window and perturbed solve reached optimize()
  ok   a long-lived process retains no more per solve than B4 (10 MiB over a year of 10-minute cycles)
  parent RSS watermark growth over the memory pass: 0.1 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/pv+cycle; shoulder/tariff; shoulder/tariff+cycle; shoulder/tariff+pv; shoulder/tariff+pv+cycle; summer/1z/dhw; summer/1z/dhw/fuse-cap; summer/1z/space; summer/1z/space/valve; summer/2z/dhw; summer/2z/dhw/pin-off; summer/2z/space; summer/2z/space/valve-direct-slab; summer/2z/space/wood-two-tank; summer_negative/1z/dhw; summer_negative/1z/space; summer_negative/2z/dhw; summer_negative/2z/space; typical_slab/shoulder; typical_slab/winter; winter/1z/dhw; winter/1z/space; winter/1z/space/pin-off; winter/2z/dhw; winter/2z/space; winter/cycle; winter/pv; winter/pv+cycle; winter/tariff; winter/tariff+cycle; winter/tariff+pv; winter/tariff+pv+cycle; winter_extreme/1z/dhw; winter_extreme/1z/space; winter_extreme/2z/dhw; winter_extreme/2z/space; winter_mild/1z/dhw; winter_mild/1z/space; winter_mild/2z/dhw; winter_mild/2z/space
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 188.9 s of solver CPU against 2.0 s of reference CPU = 95.77x; budget is 68.54x
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [188.9 s of solver CPU vs 2.0 s of reference CPU = 95.77x, over the 68.54x budget]
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 0.83x (352x x 1.1 wobble), sweep budget 0.72x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
  ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
  thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
  ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
  ok   no scenario hits the absolute pathological-solve ceiling

-- Economics
  ok   winter: cheaper than holding the setpoint
  ok   winter_extreme: cheaper than holding the setpoint
  ok   shoulder: cheaper than holding the setpoint
  ok   a flat price curve produces no fictitious saving
  ok   a flat price curve still respects comfort
  ok   a wider price spread yields a larger saving
  ok   a higher comfort weight is warmer, across the documented range
  ok   a higher comfort weight saves less, across the documented range
  ok   the README's comfort-weight table still holds
  ok   solver noise under an economically nil perturbation stays small
  ok   a capacity tariff lowers the projected peak
  ok   and does not wreck comfort doing it
  ok   a cycling cost reduces compressor starts
  ok   PV surplus is self-consumed
  ok   a more efficient heat pump is never worse, and is better somewhere
  ok   a leakier, larger house costs more to heat

-- Edge conditions
  ok   all 17 edge conditions produce a sound plan
  ok   an undersized pump runs flat out rather than giving up
  ok   negative prices are exploited rather than ignored
  ok   the baseline scenario plans electric hot water inside the 2 h horizon
  ok   an external heat source suppresses electric hot water
  ok   suppression lowers total electric DHW energy, not just moves it

8 of 133 STRESS CHECKS FAILED

```

TOKENS input_tokens=80 output_tokens=20957 cache_creation_input_tokens=139536 cache_read_input_tokens=4672873 turns=42
METER started=2026-12-23T03:09:39Z finished=2026-12-23T05:25:44Z wall_s=8165 logs_bytes=3231462 model=withheld(session policy bars model ids in pushed artifacts)
