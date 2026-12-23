head=1334ef29ff47db8a890044a9d4c3563cae89c761
target=HEAD
main=c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
merged-tree=8fae70a2c2e8f08fb69c77081670b1a4d498e2a8
run.sh rc=1 MODE: SCOPED -- 38 script(s) run, 6 scoped out.
selftests rc=0 policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## Failing gate scripts: features.py, entities.py, stress.py

- tests/features.py: 3 of 6493 checks fail. Re-run after the gate, beside main's copy only: head rc=1 with the same 3 FAIL lines, main rc=0 (all 6488 pass). So the reds are this diff's.
- tests/entities.py: 6 of 3255 checks fail (not re-run, not run at main). Five carry one cause: tests/features.py has 106293 lines, the frozen cap is 106226, main has 106225. The sixth is the claim-file check on direct_flow_carnot; this diff turns that name's '# may-drift:' line into a suspended comment in tests/golden/claimed_drift.txt.
- tests/stress.py: 1 of 133 checks fails. Alone-run (under the lease, nothing else running) rc=1, same check: 71.22x against the 68.54x budget; the gate's run read 71.76x. That rc is the result. stress.py was not run at main, so whether this host reads main over the budget too is unmeasured.

Notes on the replay: main is an ancestor of the head, so the merge was 'Already up to date'. The self-tests ran in a second git worktree at the same commit, so steps that write into the checkout could not disturb the gate. PR head just before this push: 1334ef29ff47db8a890044a9d4c3563cae89c761.

### features.py FAIL lines (gate run)
```
  FAIL at -10 degC the plan costs more with the option on and a +5 K bias than at bias 0  [off 72.0000, on bias 0 72.0000, on +5 K 72.0000]
  FAIL #1736 H2: an economy solve hands the quiet-period learner the configured comfort band, and an away solve hands it none (an empty house complains about nothing)  [bands []; configured 2.0, 2.0]
  FAIL null: with the switch off a fire suppresses discretionary hot water (#3862)  [fire 16.840 kW-steps, no fire 16.840]
```
### features.py FAIL lines (head re-run)
```
  FAIL at -10 degC the plan costs more with the option on and a +5 K bias than at bias 0  [off 72.0000, on bias 0 72.0000, on +5 K 72.0000]
  FAIL #1736 H2: an economy solve hands the quiet-period learner the configured comfort band, and an away solve hands it none (an empty house complains about nothing)  [bands []; configured 2.0, 2.0]
  FAIL null: with the switch off a fire suppresses discretionary hot water (#3862)  [fire 16.840 kW-steps, no fire 16.840]
```
### entities.py FAIL lines counted by its summary (the log's other FAIL lines are its fixtures' own output)
```
  FAIL the claim file stamp.py would write from this tree covers every allowed may-drift name -- each suspended entry restored with the claims deleted  [claims=[] problem="MAY-DRIFT UNCOVERED: tests/golden/claimed_drift.txt claims-for 11.0.5 while this tree is VERSION 11.0.5, and direct_flow_carnot is in the may-drift category's allowed names but is neither a may-drift entry nor a claim for THIS release. A stamp that emptied the claim list owes every suspended may-drift entry back, verbatim; a branch that suspends an entry for its own claim must carry that claim, for this VERSION, or restore the entry. The R8-P3 ruling scoping the category is enforced here because --claims-only is the check the stamp's self-check runs on the post-stamp tree, before the push."]
  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [lines: tests/features.py has 106293 lines, above the 106226 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate]
  FAIL null control (span ids): a section appended, inserted mid-file, or repeating an existing title is refused by name; the live text under the same manifest is not  [["span: tests/features.py has span 'planted freeze probe', which tests/features_frozen_budgets.json does not list; tests/features.py is frozen, so the section goes to a seam script (`--seam` names its home)", 'lines: tests/features.py has 106295 lines, above the 106276 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate'] ["span: tests/features.py has span 'planted freeze probe', which tests/features_frozen_budgets.json does not list; tests/features.py is frozen, so the section goes to a seam script (`--seam` names its home)", 'lines: tests/features.py has 106295 lines, above the 106276 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate'] ["span: tests/features.py has span 'Input staleness watchdog (item 12)#2', which tests/features_frozen_budgets.json does not list; tests/features.py is frozen, so the section goes to a seam script (`--seam` names its home)", 'lines: tests/features.py has 106294 lines, above the 106276 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate']]
  FAIL null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused  [['lines: tests/features.py has 106293 lines, above the 106226 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', "seam: tests/features_model.py holds span 'planted dhw span', whose home is tests/features_dhw.py"] ['lines: tests/features.py has 106293 lines, above the 106226 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'header: tests/features_dhw.py imports or names tests/features.py; a seam script shares no process and no kill path with the frozen file'] ['lines: tests/features.py has 106293 lines, above the 106226 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'seam: tests/features_misc.py is named for no seam; the seams are inputs, model, plan, dhw, actuation, surface, cycle']]
  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [['lines: tests/features.py has 106293 lines, above the 106226 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:8257 binds _PaCoord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it'] ['lines: tests/features.py has 106293 lines, above the 106226 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:64 binds _DsArb, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it', 'copy: tests/features_plan.py:104 binds _ds_split, a copy of a top-level binding o]
  FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [['lines: tests/features.py has 106293 lines, above the 106226 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:8262 binds _t2_coord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it'] ['lines: tests/features.py has 106293 lines, above the 106226 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate']]
6 of 3255 ENTITY CHECKS FAILED
```
### stress.py FAIL lines: gate run, then alone-run
```
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [139.0 s of solver CPU vs 1.9 s of reference CPU = 71.76x, over the 68.54x budget]
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [122.8 s of solver CPU vs 1.7 s of reference CPU = 71.22x, over the 68.54x budget]
```
### stress.py alone-run, last 60 lines
```
  winter_extreme/1z/dhw              RSS peak   125.9 MiB, attributable   0.5 MiB, traced   3.3 MiB (recorded 88 / 12 / 3.4)
  winter_extreme/1z/space            RSS peak   125.9 MiB, attributable   0.5 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   125.9 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   125.9 MiB, attributable   0.5 MiB, traced   2.2 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   125.9 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   125.9 MiB, attributable   0.5 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   125.9 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   125.9 MiB, attributable   0.5 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 39498 interns to the rebuild; filled to 1 short: traced 1.11 MiB, 4.77 without the probe's headroom step, 1.10 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  retained growth (summer/1z/space, one process, after 200 untraced + 180 traced solves): 34.0 B/solve over 60 solves; 2154.0 B/solve with 2048 B retained per optimize(); B4 199.5 B/solve; 470 optimize() calls
  ok   the retention arm's perturbation lands: 2048 B retained per solve reads over B4
  ok   the retention arm solved in one process: every warm-up, window and perturbed solve reached optimize()
  ok   a long-lived process retains no more per solve than B4 (10 MiB over a year of 10-minute cycles)
  parent RSS watermark growth over the memory pass: 0.7 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/pv+cycle; shoulder/tariff; shoulder/tariff+cycle; shoulder/tariff+pv; shoulder/tariff+pv+cycle; summer/1z/dhw; summer/1z/dhw/fuse-cap; summer/1z/space; summer/1z/space/valve; summer/2z/dhw; summer/2z/dhw/pin-off; summer/2z/space; summer/2z/space/valve-direct-slab; summer/2z/space/wood-two-tank; summer_negative/1z/dhw; summer_negative/1z/space; summer_negative/2z/dhw; summer_negative/2z/space; typical_slab/shoulder; typical_slab/winter; winter/1z/dhw; winter/1z/space; winter/1z/space/pin-off; winter/2z/dhw; winter/2z/space; winter/cycle; winter/pv; winter/pv+cycle; winter/tariff; winter/tariff+cycle; winter/tariff+pv; winter/tariff+pv+cycle; winter_extreme/1z/dhw; winter_extreme/1z/space; winter_extreme/2z/dhw; winter_extreme/2z/space; winter_mild/1z/dhw; winter_mild/1z/space; winter_mild/2z/dhw; winter_mild/2z/space
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 122.8 s of solver CPU against 1.7 s of reference CPU = 71.22x; budget is 68.54x
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [122.8 s of solver CPU vs 1.7 s of reference CPU = 71.22x, over the 68.54x budget]
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.16x (352x x 1.1 wobble), sweep budget 0.96x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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

1 of 133 STRESS CHECKS FAILED
```
### run.sh, last 60 lines
```

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
      11s  python3 tests/closure.py selftest
    1745s  python3 tests/features.py
    1134s  python3 tests/features_plan.py
      82s  python3 tests/features_surface.py
      59s  python3 tests/features_inputs.py
      46s  python3 tests/features_model.py
       7s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1587s  python3 tests/entities.py
      17s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     437s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      42s  python3 tests/config_flow_steps.py
       5s  python3 tests/assistant.py
     179s  python3 tests/cycle_lane.py
      47s  python3 tests/structure.py
      27s  python3 tests/typing_ruler.py
      10s  python3 tests/manual_plan.py
       2s  python3 tests/solar_alignment.py
      14s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     154s  python3 tests/finite_boundary.py
      80s  python3 tests/class_ratchet.py
      11s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     704s  python3 tests/env_drift.py --all c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
     102s  python3 tests/arch_score_head.py
     145s  python3 tests/validate.py
     141s  python3 tests/edge.py
     163s  python3 tests/backtest.py
     408s  python3 tests/boost_drift_replay.py
     381s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
     235s  node tests/card.mjs
       8s  node tests/card_drift.mjs c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
     901s  python3 tests/stress.py
     206s  python3 tests/harness_headers.py
    6814s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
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
### merge_train.py owed-reds (rc=0, print only)
```
arch-score / arch-score
budget-raise-gate / budget-raise-gate
codeql / Analyze (actions)
codeql / Analyze (javascript-typescript)
codeql / Analyze (python)
gate
governance / env-matrix
governance / policy-docs
governance / wave-script
hassfest / hassfest
pr-contract / pr-contract
tests / arch-instrument
tests / briefs
tests / browser
tests / closure-scope
tests / closures
tests / coverage
tests / coverage-ratchet
tests / fast (3.14)
tests / mutation
tests / typing
validate / validate-hacs
```

TOKENS input_tokens=107 output_tokens=33055 cache_creation_input_tokens=170859 cache_read_input_tokens=5693914 turns=56
METER started=2026-12-23T01:54:57Z finished=2026-12-23T04:28:12Z wall_s=9195 logs_bytes=4603553 model=withheld
