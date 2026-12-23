head=b49ec7e46e57ee66934f531773fc1bb387e54b25
target=HEAD
main=c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
merged-tree=98a90bd721747c63c55e2649fb9adac4c05b9866
run.sh rc=1 MODE: SCOPED -- 10 script(s) run, 34 scoped out.
selftests rc=1 policy-lint-mutants fragment-check probe-bridge round-metrics owner-only-launcher owner-only-channel field-coverage push-script-decisions app-push app-approval merge-main-bot dependency-graph-census verdict-bus budget-raise-gate codeql-leg-scope temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-relay record-row-generator review-packet review-carry roster-library seat-venv-recipe gh-call-log-shim outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train pin-rule ci-prelude ci-shards survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## What failed

1. `tests/entities.py` (gate, exit 1): from this PR. It ends before its summary:
   `tests/entities.py:15100: for _bp_plat in const.PLATFORMS` raises
   `AttributeError: module 'heatpump_optimizer.const' has no attribute 'PLATFORMS'`.
   The line was added by b3be224b in this PR; no `PLATFORMS` exists under custom_components/heatpump_optimizer/
   at the PR head, at main or in the merged tree. Every check after that line did not run. This alone decides FAIL.
2. `tests/harness_headers.py` (gate, exit 1): 1 of 112, a CPU-cost check at its margin on this box:
   `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` cpu=263.3s against 240s.
   Re-run alone under the gate lease: rc=0, all 112 passed, cpu=232.6s. This PR does not touch that file.
   (An earlier solo attempt exited 1 on a missing `homeassistant` module: this seat's call lacked run.sh's
   PYTHONPATH. It is the replay's fault and says nothing about the PR.)
3. Self-test step `verdict-bus` (exit 1): 1 of 271,
   `FAIL a fourth round after a ci-pending block dispatches with no note (carry 11)`.
   Re-run alone: rc=0 with 271 checks, 0 failed, on the merged tree and also on plain main. Intermittent; the
   cause was not established. The first run shared the box with the gate. This PR does not touch bus.sh.

The rc lines above are the FIRST runs; no re-run replaces one. The other 50 selected self-tests exited 0.

## owed-reds (print only)

```text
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

## tests/entities.py, last 60 lines of its section of run.log

```text
  ok   every hot-water sensor suggests a dhw_ object id (#174)
  ok   DHW Energy (lifetime) suggests sensor.heat_pump_optimizer_dhw_energy on new installs
  ok   DHW Energy (lifetime) keeps unique id ..._dhw_energy, so existing installs keep their entity id
  ok   DHW Cost (lifetime) suggests sensor.heat_pump_optimizer_dhw_cost on new installs
  ok   DHW Cost (lifetime) keeps unique id ..._dhw_cost_total, so existing installs keep their entity id
  ok   DHW Mixed Water suggests sensor.heat_pump_optimizer_dhw_mixed_water on new installs
  ok   DHW Mixed Water keeps unique id ..._dhw_mixed_water, so existing installs keep their entity id
  ok   the stat_kind headline family is four sensors
  ok   the stat_kind family shares one entity_category (#175)
  ok   and that category is primary, not Diagnostic: the card's headline is the product
  ok   prediction accuracy is unavailable until an interval has been scored (#176)
  ok   and names what it is waiting for
  ok   a real fresh coordinator's accuracy sensor is unavailable, not Unknown
  ok   with a scored interval it is available and waits for nothing
  ok   exactly the machinery sensors are Diagnostic (#177, #179)
  ok   the disabled roster is platform-wide: sensors plus the wood pair (#1335)
  ok   every disabled-by-default entity is dead on the ordinary install, the ECL110 pair included (#177, #1335)
  ok   the alive-while-disabled exception is the duplicate, not a dead sensor (#1669)
  ok   no enabled entity ships dead on the ordinary install (#1335)
  ok   the valve readout is on and available where a throttling valve is configured (#1644)
  ok   and off and unavailable where none is (#1644)
  ok   a configured non-throttling mode gates the same as none (#1644 control)
  ok   the configured-input census finds the probe temperatures and ECL110
  ok   every entity whose default should follow a configured input takes the gate
  ok   every named input-gate exception is still in the census and still ungated
  ok   no input-gated entity carries a static default beside the gate
  ok   an input-gated entity reading a probe is keyed on that probe's slot
  ok   an input-gated entity is off and unavailable with its input unconfigured
  ok   and on and available once its input is configured (#1542)
  ok   nothing the card addresses is disabled by default (#1335)
  ok   nothing the README's first-hour rows name is disabled by default (#1335)
  ok   the optimization score is unknown, still available, before any sub-score has evidence (#1335, #2258)
  ok   and names what it is waiting for (#1335)
  ok   with evidence it is available, enabled and waits for nothing
  ok   MonthlySavingsSensor is unavailable before any booked month
  ok   MonthlySavingsSensor names settled_savings_month while empty
  ok   MonthlySavingsSensor state is the open month's estimated savings_sek
  ok   MonthlySavingsSensor stays available naming why the open saving is withheld (wood: open month booked before its fuel basis)
  ok   MonthlySavingsSensor stays available naming why the open saving is withheld (wood: open month with unpriced wood hours)
  ok   MonthlySavingsSensor stays available naming why the open saving is withheld (hybrid: open month with unpriced hybrid hours)
  ok   MonthlySavingsSensor stays available naming why the open saving is withheld (no secondary heat: open month on an old reference basis)
  ok   MonthlySavingsSensor stays available naming why the open saving is withheld (no secondary heat: open month under the meter floor)
  ok   MonthlySavingsSensor states the open saving on an unchanged basis, the same after a restart and a basis change
  ok   MonthlySavingsSensor stays available with only a closed month, waiting for open_month_coverage
  ok   MonthlySavingsSensor is unavailable on a fresh install, waiting for settled_savings_month
  ok   waits_for_evidence census: every waits-for-evidence sensor is available only with a value
  ok   MonthlySavingsSensor states that a wood house's saving includes wood's heat, as the receipt event does; False without wood; the sensor's saving_wood_cost is estimated with a firewood price in force, not_counted without, absent without wood; the receipt's is its month row's, whatever price is in force
  ok   The notifications blueprint's monthly receipt says a wood house's saving subtracts an estimated firewood cost, or includes wood's heat with its cost not counted, in the card's words, and says nothing without wood
  ok   The notifications blueprint's monthly receipt says why a month under the meter floor states no saving, in the card's words, and only for that month
  ok   The notifications blueprint's input_stale message branches on unknown age_minutes and supplies a default wherever it rounds age
Traceback (most recent call last):
  File "/root/wt/tests/entities.py", line 15100, in <module>
    for _bp_plat in const.PLATFORMS:
                    ^^^^^^^^^^^^^^^
AttributeError: module 'heatpump_optimizer.const' has no attribute 'PLATFORMS'
>>> ENDED BEFORE ITS SUMMARY: python3 tests/entities.py (exit 1; last line reached: AttributeError: module 'heatpump_optimizer.const' has no attribute 'PLATFORMS')

SKIP: tests/block_duty.py (scoped out: no changed file is in its measured closure of 163 file(s))

SKIP: tests/boost_duration.py (scoped out: no changed file is in its measured closure of 153 file(s))
```

## tests/harness_headers.py, non-ok lines

```text
########## python3 tests/harness_headers.py ##########
  LEASE: tests/harness_headers.py runs under the gate lease as run.sh-2751

=== harness header EXPECTED vs RESULT (#817) ===
  dev/audit/rounds/round3/D2/dst_window_factors.py: cpu=0.7s of the 60s bound
  dev/audit/rounds/round3/D2/window_size_sweep.py: cpu=1.2s of the 60s bound
  dev/audit/rounds/round3/D5/option_doc_coverage.py: cpu=1.2s of the 60s bound
  dev/audit/rounds/round4/D10/qs_rules.py: cpu=1.3s of the 60s bound
  dev/audit/rounds/round4/D6/claims.py: cpu=4.6s of the 60s bound
  dev/audit/rounds/round4/D7/sysid_estimator_frontier.py: cpu=263.3s of the 480s bound
  FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py costs at most 50% of its CPU bound  [cpu=263.3s against 240s (50% of its 480s bound)]
  dev/audit/rounds/round4/D9/h2_cycle.py: cpu=6.9s of the 60s bound
  dev/audit/rounds/round4/D9/h7_memory_gate.py: cpu=7.9s of the 60s bound
  dev/audit/rounds/round4/D9/h9_batch_cost_loop.py: cpu=17.6s of the 60s bound

1 of 112 HARNESS HEADER CHECKS FAILED
>>> FAILED: python3 tests/harness_headers.py
```

## run.sh, last 60 lines

```text
########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
       5s  python3 tests/closure.py selftest
    2080s  python3 tests/features.py
      78s  python3 tests/entities.py
     426s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      13s  python3 tests/manual_plan.py
      97s  python3 tests/class_ratchet.py
      11s  python3 tests/layout.py
       3s  python3 tests/plan_view.py
     257s  node tests/card.mjs
     314s  python3 tests/harness_headers.py
    3027s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/arch_score_head.py did NOT run -- no changed file is in its measured closure (closure: 176 files)
  tests/assistant.py       did NOT run -- no changed file is in its measured closure (closure: 157 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/block_duty.py      did NOT run -- no changed file is in its measured closure (closure: 163 files)
  tests/boost_drift_replay.py did NOT run -- no changed file is in its measured closure (closure: 137 files)
  tests/boost_duration.py  did NOT run -- no changed file is in its measured closure (closure: 153 files)
  tests/card_drift.mjs     did NOT run -- no changed file is in its measured closure (closure: 153 files)
  tests/config_flow_steps.py did NOT run -- no changed file is in its measured closure (closure: 185 files)
  tests/cycle_lane.py      did NOT run -- no changed file is in its measured closure (closure: 136 files)
  tests/debug_collect.py   did NOT run -- no changed file is in its measured closure (closure: 147 files)
  tests/deployment_shape.py did NOT run -- no changed file is in its measured closure (closure: 178 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/env_drift.py       did NOT run -- no changed file is in its measured closure (closure: 248 files)
  tests/features_actuation.py did NOT run -- no changed file is in its measured closure (closure: 163 files)
  tests/features_cycle.py  did NOT run -- no changed file is in its measured closure (closure: 134 files)
  tests/features_dhw.py    did NOT run -- no changed file is in its measured closure (closure: 131 files)
  tests/features_inputs.py did NOT run -- no changed file is in its measured closure (closure: 152 files)
  tests/features_model.py  did NOT run -- no changed file is in its measured closure (closure: 172 files)
  tests/features_plan.py   did NOT run -- no changed file is in its measured closure (closure: 169 files)
  tests/features_surface.py did NOT run -- no changed file is in its measured closure (closure: 180 files)
  tests/finite_boundary.py did NOT run -- no changed file is in its measured closure (closure: 165 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/golden.py          did NOT run -- no changed file is in its measured closure (closure: 250 files)
  tests/guard_pins.py      did NOT run -- no changed file is in its measured closure (closure: 139 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 54 files)
  tests/solar_alignment.py did NOT run -- no changed file is in its measured closure (closure: 135 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 62 files)
  tests/structure.py       did NOT run -- no changed file is in its measured closure (closure: 132 files)
  tests/typing_ruler.py    did NOT run -- no changed file is in its measured closure (closure: 132 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

2 TEST SCRIPT(S) FAILED
```

## selftests, last 60 lines of the replay log

```text
selected 51 RUNNER_TEMP /tmp/tmpf51oo28m
launch rc=0 0s
policy-lint-mutants rc=0 246s
fragment-check rc=0 1s
probe-bridge rc=0 0s
round-metrics rc=0 78s
owner-only-launcher rc=0 101s
owner-only-channel rc=0 129s
field-coverage rc=0 28s
push-script-decisions rc=0 3s
app-push rc=0 66s
app-approval rc=0 60s
merge-main-bot rc=0 1s
dependency-graph-census rc=0 0s
verdict-bus rc=1 206s
budget-raise-gate rc=0 7s
codeql-leg-scope rc=0 0s
temp-or-machine-path rc=0 1s
bare-array-expansion rc=0 2s
push-names-the-host rc=0 6s
orchestrator-tick rc=0 5s
review-strength-enumerator rc=0 9s
critical-path-and-flow rc=0 2s
body-patch rc=0 46s
regret-oracle rc=0 81s
self-tests-outside-seat rc=0 744s
cloud-relay rc=0 308s
record-row-generator rc=0 1s
review-packet rc=0 6s
review-carry rc=0 7s
roster-library rc=0 7s
seat-venv-recipe rc=0 1s
gh-call-log-shim rc=0 11s
outside-contract rc=0 9s
tick-loop rc=0 125s
selftest-absorb rc=0 5s
hooks-setup rc=0 190s
agy-local-ports rc=0 3s
throwaway-git-helper rc=0 1s
merge-train rc=0 105s
pin-rule rc=0 0s
ci-prelude rc=0 1s
ci-shards rc=0 1s
survivor-list rc=0 0s
ci-probe-instrument rc=0 3s
ci-predictor rc=0 199s
prepr rc=0 0s
open-pr rc=0 0s
pr-args rc=0 0s
beatd rc=0 0s
update-pr rc=0 0s
selftest-scope rc=0 21s
selftest-scope-mutants rc=0 48s
unread rc=0 0s
SELFTESTS DONE bad= ['verdict-bus']
```

## verdict-bus (first run), its FAIL line and last 60 lines

```text
  FAIL a fourth round after a ci-pending block dispatches with no note (carry 11)
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.i4kPVCReCN/origin.git'
  ok   P833: packet REFUSE logs MINT-REFUSED to mint-events.jsonl
  ok   P847: dispatch logs MINTED and --nonce logs MINT-CONFIRMED to mint-events.jsonl
  ok   P837: dispatch with prior merge verdict != head appends carry-shadow.jsonl
  ok   P838: mechanical_block folds tests-red -> ci-red via policy_lint --verdict-aliases
  ok   P838: mechanical_block fails closed (rc 1) when --verdict-aliases fails
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.i4kPVCReCN/origin.git'
  ok   dispatch takes one finder's harness, never two
  ok   the packet renderer passes its self-test (each refusal signal, independence, byte identity)
  ok   push-design lands the note as design.md on design/<topic>
  ok   push-design refuses a topic outside the ref grammar
  ok   push-design-verdict lands verdict.md on design-verdict/<topic>
  ok   a verdict naming a sha other than the design tip is refused
  ok   a verdict first line outside the grammar is refused
  ok   a verdict for a topic with no design ref is refused
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.i4kPVCReCN/origin.git'
  ok   dispatch refuses a body carry its group does not hold, printing the roster op, recording nothing (CARRY 0)
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.i4kPVCReCN/origin.git'
  ok   and dispatches once the group's carries name the pull request (P310, the null control)
  ok   a body's own-group status line passes when the head ref is the group's branch (CARRY-LANDED-OWN-TOPIC)
  ok   null control: the same line under another group's head ref is still refused
  ok   an unreadable body is still reported by carry_landed, and the dispatch goes on (CARRY-LANDED-UNREAD)
  ok   the sentinel fixture's token is no group id under roster_lib.GROUP_NAME, and its cut form is one (CARRY-LANDED-SENTINEL premise)
  ok   a body ending in a literal x is read whole, not cut by the sentinel strip (CARRY-LANDED-SENTINEL)
  ok   watch --once under a live watcher's lock refuses and names its pid (P102)
  ok   null control: a dead watcher's lock is taken over, the pass runs, and its exit releases the lock
  ok   adopt: an allowlisted contributor's merge verdict on a class-F head is proposed on review/7
  ok   ... its first line the contributor's, with the provenance line and the fork's evidence
  ok   ... under a dispatch record whose reviewer is outside:<login>
  ok   ... after main's policy_lint --pr-body and carry_audit.py ran over the live body
  ok   ... and the throwaway worktree of main is gone
  ok   ... and bus.sh confirm signs and posts it as any reviewer's proposal
  ok   adopt refuses a head touching the class-R path tools/pr/x.py, moving nothing
  ok   adopt refuses a head touching the class-R path .github/workflows/x.yml, moving nothing
  ok   adopt refuses a head touching the class-R path tests/closures.json, moving nothing
  ok   adopt refuses a head touching the class-R path tests/golden/x.json, moving nothing
  ok   adopt refuses a head touching the class-R path tests/structure_budgets.json, moving nothing
  ok   adopt refuses a head touching the class-R path dev/governance/config/outside_contributors.json, moving nothing
  ok   adopt refuses a head touching the class-R path newroot.txt, moving nothing
  ok   adopt refuses a head touching the class-R path scripts/x.sh, moving nothing
  ok   adopt refuses a head touching a class-O path with no owner read, moving nothing
  ok   adopt refuses a verdict naming a commit that is not the live head, moving nothing
  ok   adopt refuses a blocked verdict, moving nothing
  ok   adopt refuses a comment whose first line is outside the grammar, moving nothing
  ok   adopt refuses a VERDICT.md whose first line is not the comment's, moving nothing
  ok   adopt refuses a review commit holding a file beside VERDICT.md and ev/, moving nothing
  ok   adopt refuses an evidence path with a space, moving nothing
  ok   adopt refuses a body main's policy_lint refuses, moving nothing
  ok   adopt refuses a body main's carry_audit refuses, moving nothing
  ok   adopt refuses a comment by an account that is not the allowlist entry, moving nothing
  ok   adopt refuses a head branch name a shell would expand, moving nothing
  ok   adopt refuses by MAIN's copy of outside.py, not this checkout's (which admits), moving nothing
  ok   adopt-from-main refuses to run from a tree that is not the main it was handed
  ok   adopt refuses when main holds no outside contract, moving nothing
  ok   no probe pipes a captured output into grep -q under pipefail (job 132617815989)
bus self-test: 271 checks, 1 failed
```

TOKENS input_tokens=83 output_tokens=19603 cache_creation_input_tokens=122528 cache_read_input_tokens=4337047 turns=42
METER started=2026-12-23T02:20:11Z finished=2026-12-23T03:30:38Z wall_s=4227 logs_bytes=1968269 model=withheld (this seat's harness forbids model ids in pushed artifacts)
