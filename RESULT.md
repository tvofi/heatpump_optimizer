head=bc2d5edb1076cd4c1cfeb0e88cb7afd6b0dfe06d
target=bc2d5edb1076cd4c1cfeb0e88cb7afd6b0dfe06d
main=8eca9cb3fb21e16dff7024536ef2558ec614783b
merged-tree=b0e81e5dff2981954259b8279b4f5825e2eb9944
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. (reason: tests/closure.py changes the gate itself, so every closure is suspect)
selftests rc=0 all 134 gated steps of selftest_scope.py (select: MODE: FULL, new tools/ file) replayed from governance.yml; first replay's five detached waiters failed only because my replay lacked selftest-scope.txt, re-run with launch + 5 waiters + unread: all rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=1
VERDICT: FAIL

NOTES: branch already contained main (merge: Already up to date). stress.py passed in the full run (527s, rc 0). owed-reds (print only) lists: arch-score, budget-raise-gate, codeql x3, gate, env-matrix, policy-docs, wave-script, hassfest, pr-contract, arch-instrument, briefs, browser, closure-scope (see log). Self-tests ran in a second worktree of the same merged tree, parallel to run.sh.
run.sh FAILED scripts: tests/entities.py (1 of 3235: the lane-docstring check 'no production closure in [tests/arch_score.py, tests/class_ratchet.py, tests/layout.py, tests/md_tables.mjs]'), tests/doc_claims.py (comment ratchet: long units 2255 -> 2256).

=== closure no-copies log (last 60) ===
COPY-CLAIMED: tests/class_ratchet.py defines 'judge', which is production's slab_seed.judge

1 test-file symbol(s) share a name with production.
A test must import the production symbol, not re-implement
it: an assertion against a copy fails when the copy changes,
not when production does. See tests/README.md -- 'import the
real thing'.

=== run.sh log failing excerpts ===
  derived (#1218): the lane reaches all 150 production files; 388 of the 946 script pairs share >= 0.80 of their production closure, among 780 comparable pairs; 15 at exactly 1.00: tests/arch_score_head.py/tests/deployment_shape.py (150), tests/arch_score_head.py/tests/entities.py (150), tests/backtest.py/tests/edge.py (38), tests/backtest.py/tests/validate.py (38), tests/block_duty.py/tests/finite_boundary.py (128), tests/block_duty.py/tests/structure.py (128), tests/block_duty.py/tests/typing_ruler.py (128), tests/deployment_shape.py/tests/entities.py (150), tests/doc_claims.py/tests/harness_headers.py (140), tests/edge.py/tests/validate.py (38), tests/env_drift.py/tests/golden.py (148), tests/features_cycle.py/tests/features_dhw.py (104), tests/finite_boundary.py/tests/structure.py (128), tests/finite_boundary.py/tests/typing_ruler.py (128), tests/structure.py/tests/typing_ruler.py (1
  FAIL and the lane's docstring is the selection-cost note, naming this block as the source of its numbers and carrying none of them (#1218, FG-1)  [missing markers -> []; no production closure in ['tests/arch_score.py', 'tests/class_ratchet.py', 'tests/layout.py', 'tests/md_tables.mjs']; hand-kept counts -> []]
1 of 3235 ENTITY CHECKS FAILED
>>> FAILED: python3 tests/entities.py
  ok   comment ratchet self-test (40-word rule, per-file and total compares, --text-only arms)
  FAIL no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)  [REFUSE scope total: long units 2255 -> 2256]

=== run.sh log (last 60) ===
  ok   a recorded run does not grade the CPU headroom (closure.py's flag)
  ok   an unrecorded run past half its bound still fails the headroom (null control)
  ok   and an unrecorded run within it passes
  ok   the executed harnesses leave their committed output byte-identical
  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 8eca9cb3fb21e16dff7024536ef2558ec614783b
       5s  python3 tests/closure.py selftest
     948s  python3 tests/features.py
     703s  python3 tests/features_plan.py
      48s  python3 tests/features_surface.py
      28s  python3 tests/features_inputs.py
      20s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1025s  python3 tests/entities.py
      12s  python3 tests/block_duty.py
       0s  python3 tests/boost_duration.py
     189s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       0s  python3 tests/wood_advisor.py
      26s  python3 tests/config_flow_steps.py
       3s  python3 tests/assistant.py
      52s  python3 tests/cycle_lane.py
      25s  python3 tests/structure.py
      19s  python3 tests/typing_ruler.py
       1s  python3 tests/ha_contract.py
       6s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       0s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
      97s  python3 tests/finite_boundary.py
      54s  python3 tests/class_ratchet.py
       4s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     344s  python3 tests/env_drift.py --all 8eca9cb3fb21e16dff7024536ef2558ec614783b
    1223s  python3 tests/arch_score.py
      57s  python3 tests/arch_score_head.py
      45s  python3 tests/validate.py
      74s  python3 tests/edge.py
      74s  python3 tests/backtest.py
     205s  python3 tests/boost_drift_replay.py
     257s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     114s  node tests/card.mjs
       0s  node tests/setup_qa_render.mjs
       5s  node tests/card_drift.mjs 8eca9cb3fb21e16dff7024536ef2558ec614783b
     527s  python3 tests/stress.py
     129s  python3 tests/harness_headers.py
    3942s  TOTAL (3 lane(s))

2 TEST SCRIPT(S) FAILED

TOKENS input_tokens=80 output_tokens=11717 cache_creation_input_tokens=77105 cache_read_input_tokens=3602609 turns=41
METER started=2026-12-19T18:02:49Z finished=2026-12-19T19:14:26Z wall_s=4297 logs_bytes=3175570 model=claude-sonnet-5-5
