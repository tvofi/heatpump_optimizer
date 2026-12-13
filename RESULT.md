head=8ba549d547e23cf2f9fb2f69db964e1b94dc1f05
target=HEAD
main=0670a3b6a6a679b8580595934506a2aaf8a6e9b8
merged-tree=39042e2915e4f5008a01079e6675895e40cd6acd
run.sh rc=1 MODE: SCOPED -- 3 script(s) run, 38 scoped out.
selftests rc=1 133 of 133 steps run (FULL: .github/workflows/governance.yml changed); 132 rc=0, loop-ledger rc=1
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

Notes (not part of the required header):
- Merge of origin/main (0670a3b6) into the PR head was clean; no unresolved paths.
- Real defect, run.sh/selftest: this PR deletes round_metrics.SUBJECT (tools/audit/seat/round_metrics.py) and loop_ledger.py:340 still calls round_metrics.SUBJECT.match, so loop_ledger's gate_reds path raises AttributeError. main still defines it (round_metrics.py:109). loop-ledger self-test: rc=1.
- run.sh: the only failing script is tests/harness_headers.py (rc=1). Environment failure, not a PR defect: under the bare python3 it raises "ModuleNotFoundError: No module named 'homeassistant'"; under /opt/hpo/venv-ha it has no scipy (dst_window_factors.py: "ModuleNotFoundError: No module named 'scipy'") and reports 54 of 112 harness-header checks failed. /opt/hpo/venv-ci has scipy but no homeassistant. No interpreter here carries both, so this script could not run correctly.
- run.sh's other scripts passed, including tests/entities.py (1137s) and tests/doc_claims.py.
- verdict-bus self-test failed once in the batch (P354 null control, rc=1) and passed on a direct re-run (bus.sh --self-test: 261 checks, 0 failed) and in the re-run batch (rc=0). Treated as a timing flake under concurrent gate load.
- Five detached-wait self-tests (prepr, open-pr, pr-args, beatd, update-pr) and regret-oracle failed in the first batch only because the runner did not execute the ungated launch/unread steps or write the scope list; in a re-run in CI order they pass (rc=0). regret-oracle's PY env expression was resolved to the setup-python default (python3).
- The selftest runner (scratchpad run_selftests.py) executes each selected step's run text through tools/ci/selftest_step.sh with SELFTEST_TRACE unset; it skips no step.

=== GATE (run.sh) and SELFTEST loop-ledger: last 60 lines of each nonzero log ===
=== GATE (run.sh) last 60 lines ===
>>> ENDED BEFORE ITS SUMMARY: python3 tests/harness_headers.py (exit 1; last line reached: gate_lock: flock-wrap refused, ciproxy-4261 holds no lease: no live gate lease to renew)

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 0670a3b6a6a679b8580595934506a2aaf8a6e9b8
       5s  python3 tests/closure.py selftest
    1137s  python3 tests/entities.py
     207s  python3 tests/doc_claims.py
       7s  python3 tests/layout.py
       1s  python3 tests/harness_headers.py
    1357s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/arch_score_head.py did NOT run -- no changed file is in its measured closure (closure: 167 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/block_duty.py      did NOT run -- no changed file is in its measured closure (closure: 151 files)
  tests/boost_drift_replay.py did NOT run -- no changed file is in its measured closure (closure: 128 files)
  tests/boost_duration.py  did NOT run -- no changed file is in its measured closure (closure: 140 files)
  tests/card.mjs           did NOT run -- no changed file is in its measured closure (closure: 146 files)
  tests/card_drift.mjs     did NOT run -- no changed file is in its measured closure (closure: 144 files)
  tests/config_flow_steps.py did NOT run -- no changed file is in its measured closure (closure: 171 files)
  tests/cycle_lane.py      did NOT run -- no changed file is in its measured closure (closure: 127 files)
  tests/debug_collect.py   did NOT run -- no changed file is in its measured closure (closure: 140 files)
  tests/deployment_shape.py did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/env_drift.py       did NOT run -- no changed file is in its measured closure (closure: 236 files)
  tests/features.py        did NOT run -- no changed file is in its measured closure (closure: 188 files)
  tests/features_actuation.py did NOT run -- no changed file is in its measured closure (closure: 151 files)
  tests/features_cycle.py  did NOT run -- no changed file is in its measured closure (closure: 125 files)
  tests/features_inputs.py did NOT run -- no changed file is in its measured closure (closure: 127 files)
  tests/features_model.py  did NOT run -- no changed file is in its measured closure (closure: 161 files)
  tests/features_plan.py   did NOT run -- no changed file is in its measured closure (closure: 157 files)
  tests/features_surface.py did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/finite_boundary.py did NOT run -- no changed file is in its measured closure (closure: 154 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/golden.py          did NOT run -- no changed file is in its measured closure (closure: 238 files)
  tests/guard_pins.py      did NOT run -- no changed file is in its measured closure (closure: 129 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/manual_plan.py     did NOT run -- no changed file is in its measured closure (closure: 147 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/plan_view.py       did NOT run -- no changed file is in its measured closure (closure: 132 files)
  tests/solar_alignment.py did NOT run -- no changed file is in its measured closure (closure: 126 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 57 files)
  tests/structure.py       did NOT run -- no changed file is in its measured closure (closure: 123 files)
  tests/typing_ruler.py    did NOT run -- no changed file is in its measured closure (closure: 123 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/wood_advisor.py    did NOT run -- no changed file is in its measured closure (closure: 132 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
RC=1

=== SELFTEST loop-ledger last 60 lines ===
ok    NULL: hotfix share: no merged group reads none, never 0%
ok    hotfix share: only a merged group counts, a machinery hotfix over them
ok    hotfix share: a product hotfix is an escape, not a machinery one
ok    hotfix share is read beside an unread loop line
ok    a non-escape hotfix owes found_by: refix reads unread, escapes stay read
ok    owned_split splits by dimension, and is unread with an unrecorded escape
ok    k counts a countermeasure's children in every period, not only its own
ok    refix counts only a follows naming a roster group
ok    a group with no entry time falls in the week unentered
ok    a group carried into a later roster is counted once in its week
ok    an unrecorded list names its first five groups, and an ellipsis only past five
ok    owed: a plain group owes nothing; a machinery hotfix owes no owned_by
ok    generation: a cycle and a missing parent are None
ok    history: each group's week is its first roster entry, carried into a later roster or not
ok    --dir has no history: its weeks are unread
ok    reds: a red and a later green run at one head_sha reads external
ok    reds: a red cleared at its head by a later edit run reads its own pull request, never external
ok    reds: a red cleared at its head by a later label run reads its own pull request, never external
ok    reds: a red cleared at its head by a later kernel-points run reads its own pull request, never external
ok    reds: a red cleared at its head by a later review run reads its own pull request, never external
ok    reds: the first later green at the head decides its kind: an edit before a code run reads the pull request
ok    NULL reds: a code run before an edit run at the head reads external, never the pull request
ok    reds: a re-judging green at a head naming no pull request reads unread
ok    reds: a green at the head whose title None does not parse reads unread, never external
ok    reds: a green at the head whose title 'Merge branch x' does not parse reads unread, never external
ok    reds: a green at the head whose title 'CI code pr=5' does not parse reads unread, never external
ok    reds: a green run before the red at its head_sha clears nothing: uncleared, never external
ok    reds: a gate red at attempt 1 and green at attempt 2 of one run reads external, on the attempt's own row
ok    reds: the same run with no job listing reads unread, the count unread with it, and is never dropped
ok    reds: a green attempt before the red one clears nothing
ok    reds: a gate that did not conclude failure is no red
ok    reds: a failed first attempt with no job listing reads unread
ok    reds: a main red with no later green and no red spell read reads uncleared, never unread
ok    reds: a run on the branch main that is no push is a head row and opens no red spell
ok    reds: a listing cached at an older attempt is no listing
ok    reds: a red cleared by a later commit of its own pull request reads #<that pull request>
ok    reds: another pull request's green clears nothing
ok    reds: the pull request's green before the red clears nothing
Traceback (most recent call last):
  File "/tmp/claude-0/-home-user-heatpump-optimizer/95bf4025-0e28-58c0-b4cb-c90862db5d94/scratchpad/wt/tools/audit/seat/loop_ledger.py", line 923, in <module>
    sys.exit(main(sys.argv[1:]))
             ~~~~^^^^^^^^^^^^^^
  File "/tmp/claude-0/-home-user-heatpump-optimizer/95bf4025-0e28-58c0-b4cb-c90862db5d94/scratchpad/wt/tools/audit/seat/loop_ledger.py", line 439, in main
    return self_test(not a.no_mutants)
  File "/tmp/claude-0/-home-user-heatpump-optimizer/95bf4025-0e28-58c0-b4cb-c90862db5d94/scratchpad/wt/tools/audit/seat/loop_ledger.py", line 915, in self_test
    _self_test_reds(check, Path(tmp), repo)
    ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^
  File "/tmp/claude-0/-home-user-heatpump-optimizer/95bf4025-0e28-58c0-b4cb-c90862db5d94/scratchpad/wt/tools/audit/seat/loop_ledger.py", line 564, in _self_test_reds
    got = lines(spell, listed, subj)
  File "/tmp/claude-0/-home-user-heatpump-optimizer/95bf4025-0e28-58c0-b4cb-c90862db5d94/scratchpad/wt/tools/audit/seat/loop_ledger.py", line 488, in lines
    return red_lines(d, (subjects or {}).get)
  File "/tmp/claude-0/-home-user-heatpump-optimizer/95bf4025-0e28-58c0-b4cb-c90862db5d94/scratchpad/wt/tools/audit/seat/loop_ledger.py", line 392, in red_lines
    got = gate_reds(Path(d), subject)
  File "/tmp/claude-0/-home-user-heatpump-optimizer/95bf4025-0e28-58c0-b4cb-c90862db5d94/scratchpad/wt/tools/audit/seat/loop_ledger.py", line 373, in gate_reds
    word, why = cause(r, attempt, gates)
                ~~~~~^^^^^^^^^^^^^^^^^^^
  File "/tmp/claude-0/-home-user-heatpump-optimizer/95bf4025-0e28-58c0-b4cb-c90862db5d94/scratchpad/wt/tools/audit/seat/loop_ledger.py", line 340, in cause
    m = round_metrics.SUBJECT.match(subject(op.get("head_sha")) or "")
        ^^^^^^^^^^^^^^^^^^^^^
AttributeError: module 'round_metrics' has no attribute 'SUBJECT'


TOKENS input_tokens=148 output_tokens=41314 cache_creation_input_tokens=109836 cache_read_input_tokens=7789636 turns=74
METER started=2026-12-13T04:03:56Z finished=2026-12-13T05:15:32Z wall_s=4296 logs_bytes=1543533 model=claude-haiku-5-5
