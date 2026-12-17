head=01d0862e04da5db345060e42a50d5a7deb346dfa
target=01d0862e04da5db345060e42a50d5a7deb346dfa
main=a4f1fc60c8d2616b9f907cb80559abdf926a13e3
merged-tree=0e43559020400be149b83cecc87e240a694c10fc
run.sh rc=1 MODE: SCOPED -- 39 script(s) run, 3 scoped out. (GOLDEN_REF=PR merge-base 870a610b; FAILED: tests/entities.py, tests/stress.py)
selftests rc=0 86 steps selected by selftest_scope.py (SCOPED -- 86 step(s) run), all replayed from the merged worktree, launch first, one RUNNER_TEMP; 0 failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

## entities.py rc=1: 2 of 3113 ENTITY CHECKS FAILED (in the merged tree; both concern tests/features*.py seam scripts)
FAIL tests/features.py keeps the freeze ... [seam: tests/features_model.py holds span 'R11-OUTSIDE-WOOD-MASONRY-HEATER: room heat in the planner, the walks and the valve laws', whose home is tests/features_surface.py]
FAIL null control (copy): ... [copy: tests/features_plan.py:7688 binds _PaCoord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py ...; copy: tests/features_plan.py:64 binds _DsArb ...; copy: tests/features_plan.py:104 binds _ds_split ...; seam: tests/features_model.py holds span 'R11-OUTSIDE-WOOD-MASONRY-HEATER: ...', whose home is tests/features_surface.py]
(the a3:/a4:/a5: FAIL and FakeCoordinator Traceback lines in that section are the suite's own negative-control output, not failures; the section ends '2 of 3113 ENTITY CHECKS FAILED')

## stress.py: lane run rc=1 (ran after all other lanes, but the replay and the structure/lint checks overlapped it earlier in the run, so alone-rerun below governs)
alone-run rc=1 (nothing else running, lease held, PYTHONPATH=tests/hastub as run.sh sets it; my first two alone attempts died on ModuleNotFoundError homeassistant, a replay env slip, discarded)
FAIL the sweep as a whole costs what it has always cost, relative to this machine  [186.5 s of solver CPU vs 2.7 s of reference CPU = 69.05x, over the 68.54x budget]
1 of 123 STRESS CHECKS FAILED
(a 0.7% overshoot of a timing budget; likely a machine-noise failure, but reported as measured)

TOKENS input_tokens=221 output_tokens=46063 cache_creation_input_tokens=216746 cache_read_input_tokens=8512830 turns=114
METER started=2026-12-17T05:22:43Z finished=2026-12-17T07:52:41Z wall_s=8998 logs_bytes=3006009 model=claude-sonnet-5-5
