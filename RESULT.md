head=efb26448b4d2bd5c1014af05bff99dddcd98371f
target=HEAD
main=e24da1b7f0dc23ab69cd691a218c8cb5ba7afaea
merged-tree=a4afd3151ea3b5afc053d0abf869e81aafa669ca
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=1 scripts run: 139 steps of governance.yml instrument-self-tests (MODE FULL, selection from tools/ci/selftest_scope.py select); 132 passed, 7 non-zero: regret-oracle (first pass only, env replay artifact, rc=0 on re-run), ci-predictor, prepr, open-pr, pr-args, beatd, update-pr. Re-run of the seven in a fresh RUNNER_TEMP: regret-oracle rc=0, the other six rc=1 as before.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

NOTES (replay, not CI):
- run.sh: tests/class_ratchet.py FAILED (see tail below). Not investigated further in this run.
- ci-predictor self-test: 12 FAIL lines, all class-ratchet select and CLASS_READS checks (see tail).
- prepr, open-pr, pr-args, beatd, update-pr: each exits rc=1 at 0s; logs contain only 'No such file' for bg/<name>.pid and .log under the replay RUNNER_TEMP. The detached self-tests launched by the launch step left no status files, so these six are UNEXPLAINED and may be a replay fault, not a verdict on those scripts. Not re-verified.
- regret-oracle first pass rc=127: the replay did not expand the step's PY env expression. Re-run with PY unset: rc=0.
- harness_headers.py passed (221s); the HARNESS-TIME-BOUND special case was not needed.
- app-approval and verdict-bus ran after run.sh finished: rc=0.

==== tail: a-run.log (run.sh) ====
  ok   a recorded run does not grade the CPU headroom (closure.py's flag)
  ok   an unrecorded run past half its bound still fails the headroom (null control)
  ok   and an unrecorded run within it passes
  ok   the executed harnesses leave their committed output byte-identical
  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only e24da1b7f0dc23ab69cd691a218c8cb5ba7afaea
       6s  python3 tests/closure.py selftest
    1666s  python3 tests/features.py
    1240s  python3 tests/features_plan.py
      70s  python3 tests/features_surface.py
      45s  python3 tests/features_inputs.py
      40s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
       2s  python3 tests/features_dhw.py
    1617s  python3 tests/entities.py
      14s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     234s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      33s  python3 tests/config_flow_steps.py
       3s  python3 tests/assistant.py
     148s  python3 tests/cycle_lane.py
      29s  python3 tests/structure.py
      21s  python3 tests/typing_ruler.py
       0s  python3 tests/ha_contract.py
       8s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      11s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     117s  python3 tests/finite_boundary.py
      71s  python3 tests/class_ratchet.py
       6s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     504s  python3 tests/env_drift.py --all e24da1b7f0dc23ab69cd691a218c8cb5ba7afaea
    2313s  python3 tests/arch_score.py
     104s  python3 tests/arch_score_head.py
      50s  python3 tests/validate.py
      72s  python3 tests/edge.py
     128s  python3 tests/backtest.py
     411s  python3 tests/boost_drift_replay.py
     460s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     239s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
       7s  node tests/card_drift.mjs e24da1b7f0dc23ab69cd691a218c8cb5ba7afaea
     848s  python3 tests/stress.py
     221s  python3 tests/harness_headers.py
    6464s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED
==== tail: rerun/ci-predictor.log ====
  ok   a base on main's line is its own tip (null)
  ok   ci_tree_run names main_line_tip origin/main on one `# mut:stackbase` line
  ok   a bare-name import executed in process makes seat/grammar.py UNDER-SCOPED INERT (fail-before)
  ok   and neither arm reads seat/grammar.py as INERT READS or pairs it for --apply-inert
  ok   a bare-name import executed in process makes seat/nested.py UNDER-SCOPED INERT (fail-before)
  ok   and neither arm reads seat/nested.py as INERT READS or pairs it for --apply-inert
  ok   a bare-name import executed in process makes seat/spelled.py UNDER-SCOPED INERT (fail-before)
  ok   and neither arm reads seat/spelled.py as INERT READS or pairs it for --apply-inert
  ok   a bare-name import executed in process makes seat/sub/leaf.py UNDER-SCOPED INERT (fail-before)
  ok   and neither arm reads seat/sub/leaf.py as INERT READS or pairs it for --apply-inert
  ok   the executing script is named for its --single re-record
  ok   its repair line names INERT_EXCEPT, not --apply-inert
  ok   null control: no UNDER-SCOPED INERT line, no such repair line
  ok   null control: a new INERT sibling nothing imports stays INERT READS and paired
  ok   null control: the same edge to a non-INERT target is plain UNDER-SCOPED, unpaired
  ok   a package's `from datetime import x` draws no edge to its own datetime.py
  ok   null control: the same directory with no __init__.py is a script's own root
  ok   a name both a SEARCH root and the own directory resolve takes the SEARCH root's
  ok   null control: with no SEARCH candidate the own directory resolves it
  ok   the --single repair line sums the scripts' per-script recordings (42 s), not a legacy table's
  ok   null control: a script with no recording adds 0 s
  FAIL class-ratchet: every class in class_ratchet.json has a CLASS_READS entry -- ['N-order-coupling', 'N-record-before-send', 'N-restore-race', 'N-unbudgeted-background']
  ok   class-ratchet: class-ratchet runs under --record-self-tests and by name, never on a default call
  ok   class-ratchet: select: the config selects every ratcheted class
  FAIL class-ratchet: select: a tests/hastub module selects the three classes that import the package, and N-finally-return
  FAIL class-ratchet: select: a translation selects only N-leaf-imports-solver
  FAIL class-ratchet: select: tools/audit/enumerate.py and a round's D1/s3/out file select N-swallowed-failure
  FAIL class-ratchet: select: manifest.json selects the three classes that find the tree by it
  ok   class-ratchet: select: a nested package .py selects the recursive classes and no top-level-only one
  ok   class-ratchet: domain: every tracked file the 15 quick enumerators open selects its class
  ok   class-ratchet: domain null: a read outside every scope, and a class the hook read nothing for, are named
  ok   class-ratchet: domain: the hook follows a child process given a PYTHONPATH of its own
  FAIL class-ratchet: select: empty and non-py docs diffs select no class
  FAIL class-ratchet: select: www JS is skipped under --no-card and selected without it
  FAIL class-ratchet: select: tools/other.py selects only N-finally-return
  FAIL class-ratchet: select: tools/replay/export.py selects N-finally-return and N-silent-zero
  FAIL class-ratchet: select: services.yaml selects only N-step-grid
  ok   class-ratchet: select: top-level package .py selects every ratcheted class
  FAIL class-ratchet: select: touching an enumerator selects that class and N-finally-return
  ok   class-ratchet: select: touching ratchet.py selects every ratcheted class
  FAIL class-ratchet: select: a round-directory read selects its class with no round hardcoded
  ok   class-ratchet: select: an unknown class id fails closed on any non-empty diff
  ok   class-ratchet: null control 1 (non-production diff) skips enumerators even when tree holds a seam
  ok   class-ratchet: null control 2 (clean production diff) runs selected classes and passes
  ok   class-ratchet: positive control (planted +1 seam) predicts fast refusal
  ok   class-ratchet: repairs() names tests/class_ratchet.py on a CLASS RATCHET prediction only
  ok   class-ratchet: drop control emits advisory note and keeps rc=0
  ok   class-ratchet: pure deletion of a production file is selected by predict() (not dropped by tracked filter)
  ok   class-ratchet: silent enumerator predicts refusal
  ok   class-ratchet: a seam line the count does not hold predicts refusal
  ok   class-ratchet: a timed-out enumerator is silent, never a count
  ok   class-ratchet: a timed-out enumerator predicts refusal
  ok   class-ratchet: an enumerator failing on `import voluptuous` is a note
  ok   class-ratchet: an enumerator failing on `import heatpump_optimizer.gone` is a refusal
  ok   class-ratchet: a missing enumerator is named missing
  ok   class-ratchet: a diff deleting the config predicts refusal; a tree without one, untouched, does not
  ok   class-ratchet: a config-only diff recording a count below the tree predicts refusal
  ok   class-ratchet: unreadable class_ratchet.json predicts refusal
  ok   every JOB value is a name gate.REQUIRED owes
ci_predict self-test: 12 failed
==== tail: rerun/prepr.log ====
cat: /tmp/tmp.kyZWJK03QH/bg/prepr.pid: No such file or directory
cat: /tmp/tmp.kyZWJK03QH/bg/prepr.log: No such file or directory
==== tail: rerun/open-pr.log ====
cat: /tmp/tmp.kyZWJK03QH/bg/open-pr.pid: No such file or directory
cat: /tmp/tmp.kyZWJK03QH/bg/open-pr.log: No such file or directory
==== tail: rerun/pr-args.log ====
cat: /tmp/tmp.kyZWJK03QH/bg/pr-args.pid: No such file or directory
cat: /tmp/tmp.kyZWJK03QH/bg/pr-args.log: No such file or directory
==== tail: rerun/beatd.log ====
cat: /tmp/tmp.kyZWJK03QH/bg/beatd.pid: No such file or directory
cat: /tmp/tmp.kyZWJK03QH/bg/beatd.log: No such file or directory
==== tail: rerun/update-pr.log ====
cat: /tmp/tmp.kyZWJK03QH/bg/update-pr.pid: No such file or directory
cat: /tmp/tmp.kyZWJK03QH/bg/update-pr.log: No such file or directory
TOKENS input_tokens=258 output_tokens=62180 cache_creation_input_tokens=232686 cache_read_input_tokens=10973798 turns=128
METER started=2026-12-23T13:47:51Z finished=2026-12-23T15:52:37Z wall_s=7486 logs_bytes=3078457 model=not-recorded (repository rule)
