head=3127a6bff392bdbbdc4bb7604e51a1fa6e80945a
target=HEAD
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=d0f0a4fd7448275de97793c3fcdec571f92bfaed
run.sh rc=1 MODE: SCOPED -- 35 script(s) run, 9 scoped out. (only tests/stress.py failed; its alone-run rc=1)
selftests rc=1 85 selected steps plus launch and unread; only prepr failed (rc 2, 1 of 628 arms; a re-run passed, below): launch policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick selftest-wiring review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop beat-job-rows selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants unread 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## Reading the two reds

Neither red was traced to this pull request's diff.

1. tests/stress.py, one check of 133: "the sweep as a whole costs what it has always cost, relative to this machine", budget 68.54x.
   - in the gate, after every other lane had finished but not under the ciproxy lease: 70.48x, rc 1
   - alone, under gate_lock --label ciproxy: 69.34x, rc 1
   - control, alone, same command at origin/main 733cc7fc7f without this pull request: 68.96x, over the same budget
   Main misses the budget on this host too. One sample per arm, so the 0.4x to 1.5x gap between the arms is not measured as noise or as an effect of the diff.
   The control's other 7 FAILs come from GOLDEN_REF naming its own commit (no baseline to compare with), not from main.
   tests/run.sh skips stress.py on a CI pull_request event (#3885); this run sets no such event.
2. Self-test step prepr, one arm of 628: "a second run in the hour reads the branch tip alone", got 0::2, wanted 0::1.
   It failed while the gate ran beside it. Re-run once at the same merged commit, with one gate process beside it: 628 passed, 0 failed, rc 0.
   tools/pr/prepr.sh is not in this diff. The cause of the extra read was not found; load is a guess. The rc above stays the first run's.

FAIL lines, both stress runs:
gate:    FAIL the sweep as a whole costs what it has always cost, relative to this machine  [120.0 s of solver CPU vs 1.7 s of reference CPU = 70.48x, over the 68.54x budget]
alone:   FAIL the sweep as a whole costs what it has always cost, relative to this machine  [115.5 s of solver CPU vs 1.7 s of reference CPU = 69.34x, over the 68.54x budget]

## How it was run

- The gate, the self-test replay and the quick checks ran at the same time in three worktrees of the one merged commit, because some self-tests write into the checkout.
- A first lone stress attempt died on import (the HA stub was not on PYTHONPATH, this seat's mistake) and measured nothing; it is not counted.
- owed-reds rc=0 (print only):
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

## run.sh, last 60 lines

    
    ########## wall clock ##########
           1s  python3 tests/env_drift.py --claims-only 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
           6s  python3 tests/closure.py selftest
        1913s  python3 tests/features.py
        1412s  python3 tests/features_plan.py
         104s  python3 tests/features_surface.py
          74s  python3 tests/features_inputs.py
          70s  python3 tests/features_model.py
           8s  python3 tests/features_actuation.py
           2s  python3 tests/features_cycle.py
           2s  python3 tests/features_dhw.py
        1783s  python3 tests/entities.py
          15s  python3 tests/block_duty.py
           1s  python3 tests/boost_duration.py
         238s  python3 tests/doc_claims.py
           1s  python3 tests/wood_advisor.py
          34s  python3 tests/config_flow_steps.py
           3s  python3 tests/assistant.py
         156s  python3 tests/cycle_lane.py
          49s  python3 tests/structure.py
          23s  python3 tests/typing_ruler.py
           9s  python3 tests/manual_plan.py
           1s  python3 tests/solar_alignment.py
          12s  python3 tests/guard_pins.py
           1s  python3 tests/debug_collect.py
         120s  python3 tests/finite_boundary.py
          60s  python3 tests/class_ratchet.py
           7s  python3 tests/layout.py
           4s  python3 tests/deployment_shape.py
         746s  python3 tests/env_drift.py --all 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
        3518s  python3 tests/arch_score.py
         115s  python3 tests/arch_score_head.py
         423s  python3 tests/boost_drift_replay.py
           2s  python3 tests/plan_view.py
         219s  node tests/card.mjs
           8s  node tests/card_drift.mjs 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
         816s  python3 tests/stress.py
         198s  python3 tests/harness_headers.py
        7124s  TOTAL (3 lane(s))
    
    ########## NOT RUN: scoped out of this gate ##########
      tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
      tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
      tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
      tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
      tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
      tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
      tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 54 files)
      tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
      tests/layout.py          ran anyway -- run_always, so no scope skips it
    
      Each line above is a claim that no file changed by this branch is in
      that script's MEASURED closure (tests/closures.json, recorded by
      tests/derive_closures.sh from real instrumented runs). The claim is
      re-checked in full: every push to main touching production runs this
      suite unscoped, so a closure that is wrong turns main red at that push.
      Run everything here and now with: GATE_SCOPE=full ./tests/run.sh
    
    1 TEST SCRIPT(S) FAILED

## stress.py alone, last 60 lines

      winter_extreme/1z/dhw              RSS peak   126.4 MiB, attributable   0.3 MiB, traced   3.3 MiB (recorded 88 / 12 / 3.4)
      winter_extreme/1z/space            RSS peak   126.4 MiB, attributable   0.3 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
      winter_extreme/2z/dhw              RSS peak   126.4 MiB, attributable   0.3 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
      winter_extreme/2z/space            RSS peak   126.4 MiB, attributable   0.3 MiB, traced   2.2 MiB (recorded 78 / 2 / 2.2)
      winter_mild/1z/dhw                 RSS peak   126.4 MiB, attributable   0.3 MiB, traced   3.3 MiB (recorded 84 / 8 / 3.5)
      winter_mild/1z/space               RSS peak   126.4 MiB, attributable   0.3 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
      winter_mild/2z/dhw                 RSS peak   126.4 MiB, attributable   0.3 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
      winter_mild/2z/space               RSS peak   126.4 MiB, attributable   0.3 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
      ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
      interned-table fill (summer/1z/space): 39187 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.10 clean
      ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
      ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
      retained growth (summer/1z/space, one process, after 200 untraced + 180 traced solves): 63.0 B/solve over 60 solves; 2104.9 B/solve with 2048 B retained per optimize(); B4 199.5 B/solve; 470 optimize() calls
      ok   the retention arm's perturbation lands: 2048 B retained per solve reads over B4
      ok   the retention arm solved in one process: every warm-up, window and perturbed solve reached optimize()
      ok   a long-lived process retains no more per solve than B4 (10 MiB over a year of 10-minute cycles)
      parent RSS watermark growth over the memory pass: 0.4 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
      ok   the memory pass probes every recorded row
      attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/pv+cycle; shoulder/tariff; shoulder/tariff+cycle; shoulder/tariff+pv; shoulder/tariff+pv+cycle; summer/1z/dhw; summer/1z/dhw/fuse-cap; summer/1z/space; summer/1z/space/valve; summer/2z/dhw; summer/2z/dhw/pin-off; summer/2z/space; summer/2z/space/valve-direct-slab; summer/2z/space/wood-two-tank; summer_negative/1z/dhw; summer_negative/1z/space; summer_negative/2z/dhw; summer_negative/2z/space; typical_slab/shoulder; typical_slab/winter; winter/1z/dhw; winter/1z/space; winter/1z/space/pin-off; winter/2z/dhw; winter/2z/space; winter/cycle; winter/pv; winter/pv+cycle; winter/tariff; winter/tariff+cycle; winter/tariff+pv; winter/tariff+pv+cycle; winter_extreme/1z/dhw; winter_extreme/1z/space; winter_extreme/2z/dhw; winter_extreme/2z/space; winter_mild/1z/dhw; winter_mild/1z/space; winter_mild/2z/dhw; winter_mild/2z/space
      ok   the probed scenarios' memory peaks stay within their recorded budgets
      ok   no probed scenario's memory got dramatically cheaper without a re-record
      ok   every memory-pass scenario has recorded peaks
      ok   the memory pass retains less than 512 MiB of RSS in the parent
      whole sweep: 115.5 s of solver CPU against 1.7 s of reference CPU = 69.34x; budget is 68.54x
      FAIL the sweep as a whole costs what it has always cost, relative to this machine  [115.5 s of solver CPU vs 1.7 s of reference CPU = 69.34x, over the 68.54x budget]
      detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
      detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
      detection on THIS machine: per-scenario ceiling 1.18x (352x x 1.1 wobble), sweep budget 0.99x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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

## prepr self-test, failing run, last 60 lines

      FAIL a second run in the hour reads the branch tip alone: every other commit's runs were final and are kept (got 0::2, wanted 0::1)

      ok   the main flow starts the summary after step 1 and ends on its result line
      ok   merged_steps: tests/structure.py passes on HEAD merged with a clean main (the (d) arm's null control)
      ok   (d) a clean merge whose tests/structure.py fails is refused, though HEAD alone passes
      ok   a full run's merged_steps leaves ci predict to step 6d
      ok   (e) under PREPR_SKIP_CODE a ci predict red on the merged main is refused
      ok   and passes once main is green again (the (e) arm's null control)
      ok   a head that does not merge cleanly with main is refused, never measured on HEAD alone
      ok   receipt: a passing run with a body writes <HEAD sha> <tree sha> in the git dir
      ok   receipt: PREPR_SKIP_CLOSURES alone still writes one
      ok   receipt: a refused run writes none
      ok   receipt: a run with no body writes none
      ok   receipt: a PREPR_SKIP_CODE run (app_push --reuse) writes none
      ok   receipt: any other PREPR_SKIP_* writes none
      ok   receipt: a dirty tree writes none
      ok   receipt: HEAD moved past the run's start (a commit landing mid-run) is refused and writes none
      ok   receipt: a run whose start HEAD was not read writes none
      ok   receipt: --body-check writes none
      ok   body_push: the receipt at the code head becomes the Prepr: trailer
      ok   body_push: a receipt at a sha not in the code head gives none, and names it
      ok   body_push: a receipt whose tree is not the head's gives none, and names it
      ok   body_push: a receipt whose tree is the head's but whose sha (an ancestor) is not gives none
      ok   (a) a PREPR_SKIP_CODE run takes no heavy slot and drops the code-keyed steps
      ok   (a) and runs tests/structure.py and ci predict on HEAD merged with main, once each
      ok   (a) a run with a body removes an earlier receipt first, so one that writes none leaves none
      ok   (a, receipt) a receipt ref at HEAD's tree covers the code lane: no heavy slot, the code-keyed steps dropped
      ok   (a, receipt) null control: with the ref deleted nothing covers it
      ok   (a, receipt) an uncovered receipt hands step 3h's trigger the paths it did not measure
      ok   (a, hotfix) the main flow on a hotfix branch prints the scope line and the hotfix code-steps line, not a receipt reuse
      ok   (a, hotfix) null control: the caller's skips set, the same branch prints no scope line and the receipt line
      ok   (hotfix) a roster-classed hotfix branch prints the scope line and the hotfix code-steps line (never a receipt claim), and defaults both skips on in this shell only
      ok   (hotfix) null control: a non-hotfix branch prints nothing and sets neither skip
      ok   (hotfix) an explicit empty PREPR_SKIP_CODE (a full code run) wins; the closures default stays
      ok   (hotfix) an explicit empty PREPR_SKIP_CLOSURES wins; the code default stays
      ok   (hotfix) explicit values pass through unchanged and, both set, no scope line; a caller's own value is still a receipt reuse
      ok   (hotfix) the hotfix code-steps line is keyed to the roster's scoping, not to the value: a caller's literal PREPR_SKIP_CODE=hotfix is a receipt reuse
      ok   (hotfix) end to end: hotfix_class answers 1 for the roster's hotfix group only, through gate_priority.py --hotfix
      ok   (hotfix) null control: the same fixture's lease priority is 2 and 1, so the 1 / 0 above is the class, not the priority
      ok   (hotfix) the main flow decides the scope once, before REUSE is read from PREPR_SKIP_CODE
      ok   (P806) app_push:* caller defaults to PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1
      ok   (P806) null control: non-app_push caller leaves skips unset
      ok   (P806) PREPR_FULL='<reason>' skips both app_push and hotfix scoping
      ok   (P806) PREPR_FULL clears inherited PREPR_SKIP_CODE and PREPR_SKIP_CLOSURES
      ok   (P806) receipt_cover is skipped when PREPR_FULL is set
      ok   (P806) blank PREPR_FULL refuses (exit 2)
      ok   (P806) code_steps_line names scoped default rather than a receipt
      ok   (P806) scopes_ledger_line refuses a D5 ledger seat over max_units
      ok   (P806) scopes_ledger_line checks all seats of a dim when ledger.max_units changes
      ok   (P806) scopes_ledger_line passes once scopes.json raises/recuts the seat (null control)
      ok   (P806) scopes_ledger_line skips when no D5/D6 ledger file changed
      ok   (P841) tools/pr/hunks.py self-test passes
      ok   (P841) lang_subsets_line prints advisory SUBSET line for strict language subset
      ok   (P841) lang_subsets_line stays silent when no subset literal is added (null control)
      ok   (P839) rule C advises when body omits a drawn LINE_REVERT site
      ok   (P839) rule C still advises when body names the line with no outcome word
      ok   (P839) rule C still advises on 'No proof for m.py:2 yet.'
      ok   (P839) rule C still advises on 'PENDING m.py:2 LINE_REVERT'
      ok   (P839) rule C is silent when body names PROOF for the LINE_REVERT site (null control)
      ok   (P839) rule C skips when no LINE_REVERT is drawn (null control)
    
    627 passed, 1 failed

TOKENS input_tokens=81 output_tokens=16688 cache_creation_input_tokens=113819 cache_read_input_tokens=4558218 turns=42
METER started=2026-12-23T07:58:53Z finished=2026-12-23T10:26:29Z wall_s=8856 logs_bytes=3166844 model=withheld (this session may not write its model id to a repository)
