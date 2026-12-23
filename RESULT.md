head=4c25f7eebffe11527fd608d6d26e88c55822d411
target=HEAD
main=0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
merged-tree=521a90af6d2d3b555819721470383946ff7d9518
run.sh rc=1 MODE: SCOPED -- 4 script(s) run, 40 scoped out.
selftests rc=1 scope launch policy-lint-mutants fragment-check probe-bridge round-metrics owner-only-launcher owner-only-channel field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot dependabot-merge-decision dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate codeql-leg-scope merge-fast-path temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick selftest-wiring review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay post-merge-record-line post-merge-bookkeeping roster-queue-runner handover-prompt pr-merger plan-page proof-watcher record-row-generator review-packet review-carry roster-editor mandate-guard-mutation-harness roster-library seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop beat-job-rows selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the figure-check figure-census pin-rule ci-prelude ci-shards gate-predicate survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants unread 
structure rc=0
policy_lint rc=1 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL
## Self-test replay (first pass then resume; the first pass stopped on a runner fault after carry-check-and-the, and the resume ran from the next step)
selftest steps run (75): scope launch policy-lint-mutants fragment-check probe-bridge round-metrics owner-only-launcher owner-only-channel field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot dependabot-merge-decision dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate codeql-leg-scope merge-fast-path temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick selftest-wiring review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay post-merge-record-line post-merge-bookkeeping roster-queue-runner handover-prompt pr-merger plan-page proof-watcher record-row-generator review-packet review-carry roster-editor mandate-guard-mutation-harness roster-library seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop beat-job-rows selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the figure-check figure-census pin-rule ci-prelude ci-shards gate-predicate survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants unread 

## policy_lint (merged tree) rc=1, log tail

.claude/workflows/fixtures/required-contexts.json
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 22628467 field `bypass_actors` is [] live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 23937752 field `bypass_actors[0].actor_id` is null live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 23937752 field `bypass_actors[0].actor_type` is "DeployKey" live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 23937752 field `bypass_actors[0].bypass_mode` is "always" live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 28726563 field `bypass_actors[0].actor_id` is 5003531 live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 28726563 field `bypass_actors[0].actor_type` is "Integration" live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 28726563 field `bypass_actors[0].bypass_mode` is "always" live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 28726563 field `bypass_actors[1].actor_id` is null live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 28726563 field `bypass_actors[1].actor_type` is "DeployKey" live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 28726563 field `bypass_actors[1].bypass_mode` is "always" live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 28726572 field `bypass_actors` is [] live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.

KNOWN-BAD: 5 of 5 recorded defect(s) still present, in 6 recorded occurrence(s)

TOTAL: 11 error(s) across 58 policy file(s)

FIXTURE ok: 97 error(s) hold 288 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/

## policy_lint_mutants rc=1, log
MUTANTS: the entry point exited 1 on the corpus as it stands. The null control above passed in-process, so this lane does not believe the tree is red; an entry that refuses a healthy corpus fails every arm below for free. First refusal: (refused with no FIXTURE line)

## self-tests-outside-seat rc=1 (first pass), log tail
ok   input_note names the read and a replayed cache
ok   run --via rest: the rest read builds the PR list
ok   run --via rest: sizes_provenance ends naming fetch_rest
ok   run --via graphql (null): sizes_provenance ends naming fetch
ok   run --prs-cache: sizes_provenance ends naming the replay, no read made
ok   branch maps R9-A to #11
ok   a roster `merged in #N` pointer maps R9-B to #12
ok   resume.commit as a merge commit maps R9-C to #13, its branch adds #14
ok   a shared roster branch naming a group in its title maps nothing
ok   start is the dispatch stamp when it is earliest (R9-B 20.0 h)
ok   a repeated (verdict, head) counts once: R9-B rounds 2, blocked 1
ok   a group with no merged PR is not a row
ok   R9-C's hours are its two parts' 6 h + 4 h, not the 12 h span with the gap
ok   cited_carries: ranges and lists, not the remainder, not forward-carry
ok   cited_carries: a `Carry: R9-X` marker cites nothing
ok   cited_carries: a forward-carry disposition saying Done counts, one not in this diff does not
ok   cited_carries: `not done here` cites nothing
ok   pctl is linear: p75 of 1..4 is 3.25
ok   model: the round cost is the Theil-Sen slope, median of 8..15 = 11.5 h
ok   model: first_round_hours is the p75 of the round-adjusted hours (14.0)
ok   model: sizes_hours composes it with the mean rounds: 14 + 0.8 x 11.5 = 23.2
ok   model: a cell of n>=5 is published per class, one under MIN_CELL is not
ok   round_slope is the median pairwise slope, not the mean (5.5, not 9.25)
ok   round_slope does not depend on row order: ascending, reversed and shuffled rows agree (5.5)
ok   model: a larger size planning shorter is lifted to the smaller's hours, and says so
ok   model: carry_baseline is the median carries per size
ok   model: carry_hours is the slope of round-adjusted hours on carries
ok   model: an unmeasured size is absent, never imputed
ok   part_rows: R9-C's part 2, 4.0 h, 4 carries
ok   carry_model: hours per part and a part's carry capacity (p90)
ok   carry_model: the capacity is the p90 of carries per part, not the median (16.0)
ok   carry_model null: no part cites a carry -> no model
ok   held_rows: carry 1 answered, five open
ok   held_report a: a carry whose P-number landed in a future group's carry
ok   held_report b: a carry a merged body forward-carried by number to a future group
ok   held_report c: text only another HELD group carries is owned here, and a forward by number whose words do not match the carry is not a forward (null control)
ok   held_report c: text three groups carry is boilerplate, not a landing
ok   held_report c: a carry naming P200 and P201 has not landed where only P200 did
ok   a forward marker naming a lower-case-segment group reads the whole id
ok   an upper-case forward marker reads as before (null control)
size_durations self-test: 0 failed

.claude/workflows/fixtures/required-contexts.json
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 22628467 field `bypass_actors` is [] live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 23937752 field `bypass_actors[0].actor_id` is null live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 23937752 field `bypass_actors[0].actor_type` is "DeployKey" live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 23937752 field `bypass_actors[0].bypass_mode` is "always" live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 28726563 field `bypass_actors[0].actor_id` is 5003531 live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 28726563 field `bypass_actors[0].actor_type` is "Integration" live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 28726563 field `bypass_actors[0].bypass_mode` is "always" live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 28726563 field `bypass_actors[1].actor_id` is null live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 28726563 field `bypass_actors[1].actor_type` is "DeployKey" live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 28726563 field `bypass_actors[1].bypass_mode` is "always" live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.
  ERROR   [required-contexts] .claude/workflows/fixtures/required-contexts.json: ruleset 28726572 field `bypass_actors` is [] live, (absent) recorded. The boundary changed or the record is wrong: re-record .claude/workflows/fixtures/required-contexts.json by hand and re-read every assertion site against it.

KNOWN-BAD: 5 of 5 recorded defect(s) still present, in 6 recorded occurrence(s)

TOTAL: 11 error(s) across 58 policy file(s)

FIXTURE ok: 97 error(s) hold 288 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/

## run.sh rc=1, log tail
########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
       5s  python3 tests/closure.py selftest
    1206s  python3 tests/entities.py
     218s  python3 tests/doc_claims.py
      59s  python3 tests/class_ratchet.py
       6s  python3 tests/layout.py
     180s  python3 tests/harness_headers.py
    1675s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/arch_score_head.py did NOT run -- no changed file is in its measured closure (closure: 176 files)
  tests/assistant.py       did NOT run -- no changed file is in its measured closure (closure: 157 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/block_duty.py      did NOT run -- no changed file is in its measured closure (closure: 163 files)
  tests/boost_drift_replay.py did NOT run -- no changed file is in its measured closure (closure: 137 files)
  tests/boost_duration.py  did NOT run -- no changed file is in its measured closure (closure: 153 files)
  tests/card.mjs           did NOT run -- no changed file is in its measured closure (closure: 184 files)
  tests/card_drift.mjs     did NOT run -- no changed file is in its measured closure (closure: 153 files)
  tests/config_flow_steps.py did NOT run -- no changed file is in its measured closure (closure: 185 files)
  tests/cycle_lane.py      did NOT run -- no changed file is in its measured closure (closure: 136 files)
  tests/debug_collect.py   did NOT run -- no changed file is in its measured closure (closure: 147 files)
  tests/deployment_shape.py did NOT run -- no changed file is in its measured closure (closure: 178 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/env_drift.py       did NOT run -- no changed file is in its measured closure (closure: 248 files)
  tests/features.py        did NOT run -- no changed file is in its measured closure (closure: 198 files)
  tests/features_actuation.py did NOT run -- no changed file is in its measured closure (closure: 163 files)
  tests/features_cycle.py  did NOT run -- no changed file is in its measured closure (closure: 134 files)
  tests/features_dhw.py    did NOT run -- no changed file is in its measured closure (closure: 131 files)
  tests/features_inputs.py did NOT run -- no changed file is in its measured closure (closure: 152 files)
  tests/features_model.py  did NOT run -- no changed file is in its measured closure (closure: 173 files)
  tests/features_plan.py   did NOT run -- no changed file is in its measured closure (closure: 169 files)
  tests/features_surface.py did NOT run -- no changed file is in its measured closure (closure: 180 files)
  tests/finite_boundary.py did NOT run -- no changed file is in its measured closure (closure: 165 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/golden.py          did NOT run -- no changed file is in its measured closure (closure: 250 files)
  tests/guard_pins.py      did NOT run -- no changed file is in its measured closure (closure: 139 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/manual_plan.py     did NOT run -- no changed file is in its measured closure (closure: 161 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 54 files)
  tests/plan_view.py       did NOT run -- no changed file is in its measured closure (closure: 141 files)
  tests/solar_alignment.py did NOT run -- no changed file is in its measured closure (closure: 135 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 62 files)
  tests/structure.py       did NOT run -- no changed file is in its measured closure (closure: 132 files)
  tests/typing_ruler.py    did NOT run -- no changed file is in its measured closure (closure: 132 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/wood_advisor.py    did NOT run -- no changed file is in its measured closure (closure: 141 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
TOKENS input_tokens=170 output_tokens=48023 cache_creation_input_tokens=149256 cache_read_input_tokens=8308690 turns=85
METER started=2026-12-23T14:19:27Z finished=2026-12-23T15:23:10Z wall_s=3823 logs_bytes=1356942 model=claude-haiku-5-5
