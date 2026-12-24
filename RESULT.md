VERDICT: INCOMPLETE
head=3e7dd8f4b75ec05e0268e110c4086301e9201ec2
target=3e7dd8f4b75ec05e0268e110c4086301e9201ec2
main=29be5a78490e575a46c17cc2798f3d868a6f12c8
tree=e3f2d727a36f6c4ac926ae591c01c0ec5e6d1639
merged=f3785cd57eaf20167aecfe5b05c537bb80e43f5e

Planned commands (rc, in run order):
python3 tests/structure.py rc=0
python3 tests/class_ratchet.py rc=0
python3 tests/features_model.py rc=0
python3 tests/features_cycle.py rc=0
python3 tests/features_inputs.py rc=0
python3 tests/features_plan.py rc=0
python3 tests/features.py rc=1
python3 tests/entities.py rc=0
python3 tests/guard_pins.py rc=0
python3 -I tools/audit/fold_ledger.py check (merged tree as is) rc=0
node tools/policy/policy_lint.mjs rc=0
python tests/closure.py no-copies rc=0
derive_closures.sh (full, record-only) rc=0
closure.py check (full) rc=0
GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh rc=1
python3 tests/mutation_table.py --base origin/main --max 0 rc=0
python3 tests/stress.py rc=1
instrument-self-tests[2] Choose the self-tests this diff reaches rc=0
instrument-self-tests[3] Install strace for the read-set measurement rc=0
instrument-self-tests[4] Start the five slowest self-tests beside the rest of the job rc=0
instrument-self-tests[5] Refuse a corpus or record-mode check that survives its own deletion rc=0
instrument-self-tests[6] Show the fragment check refusing its own perturbation rc=0
instrument-self-tests[7] Show the lane-skip decision refusing every unsafe skip rc=0
instrument-self-tests[8] Show the probe bridge deriving the reference and refusing without a probed run rc=0
instrument-self-tests[9] Show the plan page stager refusing a page it may not publish rc=0
instrument-self-tests[10] Show the outside intake owing, answering once and refusing its fixtures rc=0
instrument-self-tests[11] Show the bottleneck alert tripping each rule once and silent on its null control rc=0
instrument-self-tests[12] Show the scorecard holding each of its lines to its null control rc=0
instrument-self-tests[13] Show the stable tools ref promoting only a machinery-green commit of main, fast-forward rc=0
instrument-self-tests[14] Show replay_draws passing gh's escape flag only where this gh has it rc=0
instrument-self-tests[15] Show the round metrics reading unread on an empty input and each read on a planted one rc=0
instrument-self-tests[16] Show the token ledger keying usage per seat and leaving an unledgered class unread rc=0
instrument-self-tests[17] Show the session reads counting rule loads, refusals with their outcome and workflow runs rc=0
instrument-self-tests[18] Show planted-defect recall refusing an unsound plant and reading unread on no input rc=0
instrument-self-tests[19] Show the two-finder overlap estimate counting after the judge and reading unread on no input rc=0
instrument-self-tests[20] Show the owner-only launcher's probe refusing an account that can publish rc=0
instrument-self-tests[21] Show the corpus mirror pausing at its cursor under a rate limit and resuming exactly rc=0
instrument-self-tests[22] Show the leak detectors firing on a planted twin and quiet once it is masked rc=0
instrument-self-tests[23] Show a planted owner-only canary reaching no public path of the audit pipeline rc=0
instrument-self-tests[24] Show the loop ledger reading unread on an empty or partial ledger and each read on a recorded one rc=0
instrument-self-tests[25] Show field coverage refusing each shape it exists to refuse rc=0
instrument-self-tests[26] Show the product page's day generator holding its planner invariants rc=0
instrument-self-tests[27] Show the comment poster refusing every body it cannot vouch for rc=0
instrument-self-tests[28] Show the record-predicate sweep refusing its own perturbations rc=0
instrument-self-tests[29] Show the push script's decisions refusing their own fixtures rc=0
instrument-self-tests[30] Show the App push refusing its own fixtures rc=1
instrument-self-tests[31] Show the App approval refusing its own fixtures rc=0
instrument-self-tests[32] Show the merge-main bot refusing its own fixtures rc=0
instrument-self-tests[33] Show the superseded-run canceller refusing its own fixtures rc=0
instrument-self-tests[34] Show the figure-block renderer refusing its own fixtures rc=0
instrument-self-tests[35] Show the Dependabot merge decision refusing its own fixtures rc=0
instrument-self-tests[36] Show the dependency-graph census refusing its own fixtures rc=0
instrument-self-tests[37] Show the App verdict poster refusing its own fixtures rc=0
instrument-self-tests[38] Show the verdict bus refusing its own fixtures rc=0
instrument-self-tests[39] Show the budget-raise gate refusing its own fixtures rc=0
instrument-self-tests[40] Show the machinery ratchet refusing its own fixtures rc=0
instrument-self-tests[41] Show the CodeQL leg scope refusing every unsafe skip rc=0
instrument-self-tests[42] Show the merge fast path refusing its own fixtures rc=0
instrument-self-tests[43] Show the P3 move ledger and holdout check refusing their own fixtures rc=0
instrument-self-tests[44] Refuse a temp or machine path in a tracked script or decision rc=0
instrument-self-tests[45] Refuse a bare array expansion in a set -u script rc=0
instrument-self-tests[46] Refuse a push that names the host, and an unregistered pusher rc=0
instrument-self-tests[47] Render the sweep template, and the policy re-read predicate rc=0
instrument-self-tests[48] Show the orchestrator tick deciding its own fixtures rc=0
instrument-self-tests[49] Refuse a self-testing seat instrument that no step runs rc=0
instrument-self-tests[50] Show the review-strength enumerator deciding its own fixtures rc=0
instrument-self-tests[51] Show the critical-path and flow instruments deciding their own fixtures rc=0
instrument-self-tests[52] Show the body PATCH refusing its own fixtures rc=0
instrument-self-tests[54] Show the regret oracle reading its planted and null controls rc=0
instrument-self-tests[55] Show the self-tests outside tools/audit/seat/ refusing their own fixtures rc=0
instrument-self-tests[56] Show the CI watcher refusing its own fixtures rc=0
instrument-self-tests[57] Show the cloud dispatcher refusing its own fixtures rc=0
instrument-self-tests[58] Show the cloud relay refusing its own fixtures rc=0
instrument-self-tests[59] Show the obligations ledger refusing its own fixtures rc=0
instrument-self-tests[60] Show the post-merge record line refusing its own fixtures rc=0
instrument-self-tests[61] Show the post-merge bookkeeping refusing its own fixtures rc=0
instrument-self-tests[62] Show the roster queue runner refusing its own fixtures rc=0
instrument-self-tests[63] Show the owed-line reader refusing a stale board and a lapsed acknowledgement rc=0
instrument-self-tests[64] Show the topic grammar refusing a bare number and a prefix as family members rc=0
instrument-self-tests[65] Show the detached launcher refusing its own fixtures rc=0
instrument-self-tests[66] Show the delivery-row writer refusing its own fixtures rc=0
instrument-self-tests[67] Show the failure-log reader refusing its own fixtures rc=0
instrument-self-tests[68] Show the features block refusing its own fixtures rc=0
instrument-self-tests[69] Show the mutant driver killing, sparing and restoring its own fixtures rc=0
instrument-self-tests[70] Show the handoff push refusing its own fixtures rc=0
instrument-self-tests[71] Show the handover prompt refusing its own fixtures rc=0
instrument-self-tests[72] Show the PR merger refusing its own fixtures rc=0
instrument-self-tests[73] Show the moved-path reader refusing its own fixtures rc=0
instrument-self-tests[74] Show the plan table refusing its own fixtures rc=0
instrument-self-tests[75] Show the gantt drift reader refusing its own fixtures rc=0
instrument-self-tests[76] Show the plan page refusing its own fixtures rc=0
instrument-self-tests[77] Show the dispatch cap refusing its own fixtures rc=0
instrument-self-tests[78] Show the CI-priority rule and the train pause refusing their own fixtures rc=0
instrument-self-tests[79] Show the open driver refusing its own fixtures rc=0
instrument-self-tests[80] Show the seat generation token and session lock refusing their own fixtures rc=0
instrument-self-tests[81] Show the proof watcher refusing its own fixtures rc=0
instrument-self-tests[82] Show the ref pruner refusing its own fixtures rc=0
instrument-self-tests[83] Show the round closeout refusing its own fixtures rc=0
instrument-self-tests[84] Show the programme pulse refusing its own fixtures rc=0
instrument-self-tests[85] Show the record-row generator refusing its own fixtures rc=0
instrument-self-tests[86] Show the workflow read runner refusing its own fixtures rc=0
instrument-self-tests[87] Show the resume renderer refusing its own fixtures rc=0
instrument-self-tests[88] Show the review packet refusing its own fixtures rc=0
instrument-self-tests[89] Show the review carry deciding its own fixtures rc=0
instrument-self-tests[90] Show the roster editor refusing its own fixtures rc=0
instrument-self-tests[91] Show the roster-ops mutation harness pinning its own plants rc=0
instrument-self-tests[92] Show the stamp round-close mutation harness pinning its own plants rc=0
instrument-self-tests[93] Show the ledger mutation harness pinning its own plants rc=0
instrument-self-tests[94] Show the mandate-guard mutation harness pinning its own plants rc=0
instrument-self-tests[95] Show the roster library refusing its own fixtures rc=0
instrument-self-tests[96] Show the roster-sync reconciler refusing its own fixtures rc=0
instrument-self-tests[97] Show the twin-run reader refusing its own fixtures rc=0
instrument-self-tests[98] Show the seat venv recipe refusing its own fixtures rc=0
instrument-self-tests[99] Show the gh call-log shim refusing its own fixtures rc=0
instrument-self-tests[100] Show the cloud setup profile refusing its own fixtures rc=0
instrument-self-tests[101] Show the state-doc writer refusing its own fixtures rc=0
instrument-self-tests[102] Show the outside-contributor contract (tools/pr/outside.py) refusing its own fixtures rc=0
instrument-self-tests[103] Show the tick loop refusing its own fixtures rc=0
instrument-self-tests[104] Show the heartbeat andon refusing its own fixtures rc=0
instrument-self-tests[105] Show the beat's job rows refusing their own fixtures rc=0
instrument-self-tests[106] Show the selftest-absorb beat row absorbing main's red runs at the tip and refusing its fixtures rc=0
instrument-self-tests[107] Show the hook installer refusing its own fixtures rc=0
instrument-self-tests[108] Show the offline spy refusing its own fixtures rc=0
instrument-self-tests[109] Show the Antigravity local ports refusing unset env, host paths, and invalid states rc=0
instrument-self-tests[110] Refuse a throwaway git repository built without the shared helper rc=0
instrument-self-tests[111] Show the merge train refusing its own fixtures rc=0
instrument-self-tests[112] Show the head-readiness table answering its own fixtures rc=0
instrument-self-tests[113] Show the carry check and the queue pre-flight refusing their own fixtures rc=0
instrument-self-tests[114] Show the train launcher refusing its own fixtures rc=0
instrument-self-tests[115] Show the figure check refusing its own fixtures rc=0
instrument-self-tests[116] Show the figure census pinning its counting rule rc=0
instrument-self-tests[117] Show the pin rule refusing every probe and admitting its controls rc=0
instrument-self-tests[118] Show the GitHub REST client (tools/ci/ghapi.py) refusing its own fixtures rc=0
instrument-self-tests[119] Show the CI prelude (tools/ci/prelude.py) refusing its own fixtures rc=0
instrument-self-tests[120] Show the fast-lane shard planner (tools/ci/shards.py) refusing its own fixtures rc=0
instrument-self-tests[121] Show the gate predicate (tools/ci/gate.py) refusing its own fixtures rc=0
instrument-self-tests[122] Show the gate sweep (tools/ci/sweep.py) refusing its own fixtures rc=0
instrument-self-tests[123] Show the code-scanning alert lister (tools/ci/alert_list.py) refusing its own fixtures rc=0
instrument-self-tests[124] Show the ruleset cut-over instrument (tools/ci/ruleset_cutover.py) refusing its own fixtures rc=0
instrument-self-tests[125] Show the sweep driver (tools/audit/seat/sweep_driver.py) refusing its own fixtures rc=0
instrument-self-tests[126] Show the beat's Gantt, verdict-audit, owed-watch and churn-guard instruments (sweep_gantt.py, verdict_audit.py, owed_watch.py, churn_guard.py) refusing their own fixtures rc=0
instrument-self-tests[127] Show the survivor-list check (tools/audit/seat/survivor_list.py) refusing its own fixtures rc=0
instrument-self-tests[128] Show the mutant router (tools/audit/seat/mutant_router.py) refusing its own fixtures rc=0
instrument-self-tests[129] Show the CI probe instrument (tools/audit/seat/ci_probe.py) refusing its own fixtures rc=0
instrument-self-tests[130] Show the code-scanning wait (tools/ci/codescan_wait.py) driving alert_list over fakes rc=0
instrument-self-tests[131] Show the CI predictor (tools/pr/ci_predict.py) predicting pr-contract's carry refusal rc=0
instrument-self-tests[132] Show the local alert lister (tools/pr/local_alerts.py) refusing its own fixtures rc=0
instrument-self-tests[133] Show the alert lister's mutants each refused by its self-test rc=0
instrument-self-tests[134] Show the pre-PR self-check refusing its own fixtures rc=0
instrument-self-tests[135] Show the PR opener (delivery_row.sh's and pr_args.sh's self-tests) refusing its own fixtures rc=0
instrument-self-tests[136] Show the PR argument builder refusing its own fixtures rc=0
instrument-self-tests[137] Show the supervised beat refusing its own fixtures rc=0
instrument-self-tests[138] Show the PR updater (delivery_row.sh's and pr_args.sh's self-tests) refusing its own fixtures rc=0
instrument-self-tests[139] Show the self-test scope (tools/ci/selftest_scope.py) refusing its own fixtures rc=0
instrument-self-tests[140] Show the self-test scope refusing each mutant of its trace rules rc=0
instrument-self-tests[141] Refuse a self-test read set the committed table misses rc=1
instrument-self-tests[144] Refuse a detached self-test whose status no step read rc=0
wave-script[2] Restore the check source from the base commit rc=0
wave-script[3] Drive the wave script's branching rc=0
wave-script[5] Refuse two readers of one concept that disagree rc=0
wave-script[6] Show the agreement lane refusing each shape it exists to refuse rc=0
wave-script[7] Check the bug-class register against the rounds in the tree rc=0
python3 -I tools/audit/fold_ledger.py check (in wave-script) rc=0

FAIL python3 tests/features.py rc=1
--- last 40 lines of python3 tests/features.py log ---
Pump duty: the pump does not hold a write, select.pump_mode: Heating (set by the optimizer: DHW); retrying
Pump duty: the pump does not hold a write, number.dhw_set: 40.0 (set by the optimizer: 48.0); retrying
Pump duty: the pump does not hold a write, number.water_set: 53.0 (set by the optimizer: 25.0); retrying
Pump duty: writing DHW to select.pump_mode failed: pump offline
Pump duty: writing 48.0 to number.dhw_set failed: pump offline
Pump duty: writing 25.0 to number.water_set failed: pump offline
Could not persist the pump duty record: disk full
Traceback (most recent call last):
  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1077, in save_held
    await save()
  File "<repo>/tests/features.py", line 68854, in async_save
    raise RuntimeError("disk full")
RuntimeError: disk full
Pump duty: the pump does not hold a write, select.pump_mode: DHW (Hot Water) (set by the optimizer: heat); retrying
Pump duty: the pump does not hold a write, number.water_set: 25.0 (set by the optimizer: 55.0); retrying
Pump duty: number.water_set is declared an indoor set-point but its minimum is 25.0 degC; set its unit to Flow temperature. Not writing it.
Pump duty: number.water_set is declared an indoor set-point but its minimum is 25.0 degC; set its unit to Flow temperature. Not writing it.
Pump duty: the pump does not hold a write, switch.pump_night_mode: False (set by the optimizer: True); retrying
Could not persist learned thermal parameters: '_T1DictStore' object has no attribute 'async_wait_for_read'
Traceback (most recent call last):
  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1077, in save_held
    await save()
  File "<repo>/custom_components/heatpump_optimizer/coordinator.py", line 4840, in save
    await self._thermal_learning_store.async_wait_for_read()
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AttributeError: '_T1DictStore' object has no attribute 'async_wait_for_read'
No electricity price data available; skipping optimization until prices can be fetched
heatpump_optimizer_pa261_pump_duty: 1 stored field(s) unreadable, read as absent: ['/written/dhw_setpoint/0']
heatpump_optimizer_pa267_pump_duty: stored instant 2027-07-06T12:00:00+00:00 is ahead of the clock; bounded to 2026-06-01T12:00:00+00:00
heatpump_optimizer_test_entry_pump_duty: stored instant 2026-06-01T18:00:00 is ahead of the clock; bounded to 2026-06-01T12:00:00
heatpump_optimizer_test_entry_dhw_legionella: stored instant 2026-06-01T18:00:00 is ahead of the clock; bounded to 2026-06-01T12:00:00
heatpump_optimizer_test_entry_pump_duty: stored instant 2026-06-01T18:00:00 is ahead of the clock; bounded to 2026-06-01T12:00:00
heatpump_optimizer_test_entry_dhw_legionella: stored instant 2026-06-01T18:00:00 is ahead of the clock; bounded to 2026-06-01T12:00:00
heatpump_optimizer_f32_lead: stored instant 2027-07-06T14:00:00+02:00 is ahead of the clock; bounded to 2026-06-01T16:00:00+02:00
heatpump_optimizer_f32_lead: stored instant 2027-07-06T12:00:00 is ahead of the clock; bounded to 2026-06-01T14:00:00
/opt/hpo/venv-ci/lib/python3.14/site-packages/numpy/_core/fromnumeric.py:3862: RuntimeWarning: Mean of empty slice
  return _methods._mean(a, axis=axis, dtype=dtype,
<repo>/tests/features.py:94884: RuntimeWarning: coroutine 'HeatPumpOptimizerCoordinator.async_shutdown' was never awaited
  _ap_unload()
RuntimeWarning: Enable tracemalloc to get the object allocation traceback
FAIL GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh rc=1
--- last 40 lines of GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh log ---
      91s  python3 tests/arch_score_head.py
       1s  python3 tests/plan_view.py
     235s  node tests/card.mjs
     270s  python3 tests/harness_headers.py
    5228s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 53 files)
  tests/block_duty.py      did NOT run -- no changed file is in its measured closure (closure: 164 files)
  tests/boost_drift_replay.py did NOT run -- no changed file is in its measured closure (closure: 138 files)
  tests/card_drift.mjs     did NOT run -- no changed file is in its measured closure (closure: 154 files)
  tests/cycle_lane.py      did NOT run -- no changed file is in its measured closure (closure: 137 files)
  tests/debug_collect.py   did NOT run -- no changed file is in its measured closure (closure: 148 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 51 files)
  tests/features_cycle.py  did NOT run -- no changed file is in its measured closure (closure: 135 files)
  tests/features_dhw.py    did NOT run -- no changed file is in its measured closure (closure: 132 files)
  tests/features_inputs.py did NOT run -- no changed file is in its measured closure (closure: 153 files)
  tests/finite_boundary.py did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/guard_pins.py      did NOT run -- no changed file is in its measured closure (closure: 140 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 55 files)
  tests/solar_alignment.py did NOT run -- no changed file is in its measured closure (closure: 136 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 63 files)
  tests/structure.py       did NOT run -- no changed file is in its measured closure (closure: 133 files)
  tests/typing_ruler.py    did NOT run -- no changed file is in its measured closure (closure: 133 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 51 files)
  tests/wood_advisor.py    did NOT run -- no changed file is in its measured closure (closure: 142 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
FAIL python3 tests/stress.py rc=1
--- last 40 lines of python3 tests/stress.py log ---
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 164.8 s of solver CPU against 2.5 s of reference CPU = 66.96x; same-host sweep CPU: 164.8 s vs baseline 151.5 s = 1.0882x over 54 scenario(s); factor is 1.414x (reference ratio 66.96x vs fallback 68.54x)
  ok   the sweep as a whole costs what it has always cost, relative to this machine
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 0.69x (352x x 1.1 wobble), sweep budget 1.02x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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

1 of 136 STRESS CHECKS FAILED
FAIL instrument-self-tests[30] Show the App push refusing its own fixtures rc=1
--- last 40 lines of instrument-self-tests[30] Show the App push refusing its own fixtures log ---
ok   read-back race: the push confirms once the head becomes visible, so it succeeds
ok   and prints the read-back success line
ok   at the SECOND read (the first answered the old head)
ok   with the settle it spent printed, so the budget is visible
ok   naming the injected delay
ok   the token is revoked, the private directory gone, nothing leaked
ok   read-back never visible: it refuses
ok   with its OWN wording, so a race is told from a wedge
ok   and it is NOT reported as a refused read
ok   and no success line
ok   after the whole budget of reads and settles
ok   and the settles GROW: 1s then 3s (the exponential 5s/15s/45s shape at the injected scale)
ok   and the refusal names the real settle total, the geometric sum
ok   the token is revoked, the private directory gone, nothing leaked
ok   read-back refused: it exits non-zero
ok   with the refused wording, distinct from the not-visible one
ok   and it is NOT reported as a race
ok   and no success line
ok   the budget spent one settle and the token was revoked
ok   read-back transport failure (a 502 on the first read): retried with backoff and confirmed
ok   and prints the read-back success line
ok   at the SECOND read (the first answered 502)
ok   naming the transport detail and the first backoff step
ok   and no second settle: read 2 confirmed
ok   the token is revoked, the private directory gone, nothing leaked
ok   a body mismatch refuses on the FIRST read: zero retries, zero settles
ok   a completed read answering state=closed refuses at once (a mismatch, never retried)
ok   naming the state the read answered
ok   zero retries, zero settles: one read, no sleeping
ok   and no success line
ok   the default budget is a first read plus 3 retries, settling 5s/15s/45s (~65s of settles)
ok   --reuse with no receipt on origin pushes after the full prepr
FAIL and that prepr ran once, with no PREPR_SKIP_CODE: the fail-closed arm (b) (got '11', want '10')
ok   and app_push judges no coverage of its own: prepr's receipt_cover does
ok   REFUSE: --reuse with --row-only
ok   before any prepr, gh, git, openssl or curl call
ok   the App's push routes through prepr_receipt.py push, and no second coverage reader is left here
ok   app_mint.sh: MINT_ID=hpo-approver reads hpo-approver.{appid.txt,pem}, not the author's
ok   (null control: no MINT_ID reads hpo-author.{appid.txt,pem})
app_push self-test: 238 checks, 1 failed
FAIL instrument-self-tests[141] Refuse a self-test read set the committed table misses rc=1
--- last 40 lines of instrument-self-tests[141] Refuse a self-test read set the committed table misses log ---
  UNMEASURED step outside-contract: this run left no trace of it
  UNMEASURED step tick-loop: this run left no trace of it
  UNMEASURED step heartbeat-andon: this run left no trace of it
  UNMEASURED step beat-job-rows: this run left no trace of it
  UNMEASURED step selftest-absorb: this run left no trace of it
  UNMEASURED step hooks-setup: this run left no trace of it
  UNMEASURED step offline-spy: this run left no trace of it
  UNMEASURED step agy-local-ports: this run left no trace of it
  UNMEASURED step throwaway-git-helper: this run left no trace of it
  UNMEASURED step merge-train: this run left no trace of it
  UNMEASURED step head-readiness: this run left no trace of it
  UNMEASURED step carry-check-and-the: this run left no trace of it
  UNMEASURED step train-launcher: this run left no trace of it
  UNMEASURED step figure-check: this run left no trace of it
  UNMEASURED step figure-census: this run left no trace of it
  UNMEASURED step pin-rule: this run left no trace of it
  UNMEASURED step github-rest-client: this run left no trace of it
  UNMEASURED step ci-prelude: this run left no trace of it
  UNMEASURED step ci-shards: this run left no trace of it
  UNMEASURED step gate-predicate: this run left no trace of it
  UNMEASURED step gate-sweep: this run left no trace of it
  UNMEASURED step code-scanning-alert-lister: this run left no trace of it
  UNMEASURED step ruleset-cut-over-instrument: this run left no trace of it
  UNMEASURED step sweep-driver: this run left no trace of it
  UNMEASURED step gantt-and-verdict-audit: this run left no trace of it
  UNMEASURED step survivor-list: this run left no trace of it
  UNMEASURED step mutant-router: this run left no trace of it
  UNMEASURED step ci-probe-instrument: this run left no trace of it
  UNMEASURED step code-scanning-wait: this run left no trace of it
  UNMEASURED step ci-predictor: this run left no trace of it
  UNMEASURED step local-alert-lister: this run left no trace of it
  UNMEASURED step alert-lister-mutants: this run left no trace of it
  UNMEASURED step prepr: this run left no trace of it
  UNMEASURED step open-pr: this run left no trace of it
  UNMEASURED step pr-args: this run left no trace of it
  UNMEASURED step beatd: this run left no trace of it
  UNMEASURED step update-pr: this run left no trace of it
  UNMEASURED step selftest-scope: this run left no trace of it
  UNMEASURED step selftest-scope-mutants: this run left no trace of it
selftest_scope check: 135 gated step(s), 135 refusal(s)

stage=E-wave-script
