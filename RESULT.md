# RESULT: batchf-0bb87ad2-gate-1of4

head=0bb87ad2d4b0f6d9bf26619873e17dd89f8e7f05
target=0bb87ad2d4b0f6d9bf26619873e17dd89f8e7f05
main=659aa761a9d82437857193287e2270798c9fe431
tree=e1f1190ec4e6c3d5f3765ee6df28afd206274698

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/env_drift.py --claims-only "$PINNED" rc=0 (0 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/class_ratchet.py rc=0 (88 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py rc=0 (98 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_cycle.py rc=0 (3 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_duration.py rc=0 (0 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/config_flow_steps.py rc=0 (34 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/typing_ruler.py rc=0 (25 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/solar_alignment.py rc=0 (0 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/arch_score.py rc=1 (124 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/backtest.py rc=0 (80 s, logs/009.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/frontend.py rc=0 (0 s, logs/010.log)

    the last lines:
    | 
    | === architecture score calibration (R9-EG-A1) ===
    | multiprocessing.pool.RemoteTraceback:
    | """
    | Traceback (most recent call last):
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/multiprocessing/pool.py", line 125, in worker
    |     result = (True, func(*args, **kwds))
    |                     ~~~~^^^^^^^^^^^^^^^
    |   File "./tools/audit/archscore/calibrate.py", line 58, in _measure_case
    |     tree = cases.build(case, Path(pin), Path(tmp) / "tree")
    |   File "./tools/audit/archscore/planted/cases.py", line 80, in build
    |     case["apply"](work)
    |     ~~~~~~~~~~~~~^^^^^^
    |   File "./tools/audit/archscore/planted/cases.py", line 57, in <lambda>
    |     "base": BASE, "desc": p.stem, "apply": lambda tree, p=p: _script(p, tree)})
    |                                                              ~~~~~~~^^^^^^^^^
    |   File "./tools/audit/archscore/planted/cases.py", line 49, in _script
    |     subprocess.run([sys.executable, str(path), str(tree)], check=True, capture_output=True, text=True)
    |     ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/subprocess.py", line 578, in run
    |     raise CalledProcessError(retcode, process.args,
    |                              output=stdout, stderr=stderr)
    | subprocess.CalledProcessError: Command '['/opt/hpo/venv-ci/bin/python3', './tools/audit/archscore/planted/perturb/B4a_inplace_write_shared_dict.py', '/tmp/archscore-case-4fe3hzee/tree']' returned non-zero exit status 1.
    | """
    | 
    | The above exception was the direct cause of the following exception:
    | 
    | Traceback (most recent call last):
    |   File "./tests/arch_score.py", line 2093, in <module>
    |     raise SystemExit(main())
    |                      ~~~~^^
    |   File "./tests/arch_score.py", line 1998, in main
    |     collected = calibrate.collect(stored, jobs)
    |   File "./tools/audit/archscore/calibrate.py", line 94, in collect
    |     vecs = live_vectors(jobs, only)
    |   File "./tools/audit/archscore/calibrate.py", line 72, in live_vectors
    |     done = dict(pool.imap_unordered(_measure_case, work))
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/multiprocessing/pool.py", line 873, in next
    |     raise value
    | subprocess.CalledProcessError: Command '['/opt/hpo/venv-ci/bin/python3', './tools/audit/archscore/planted/perturb/B4a_inplace_write_shared_dict.py', '/tmp/archscore-case-4fe3hzee/tree']' returned non-zero exit status 1.
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/arch_score.py rc=1: subprocess.CalledProcessError: Command '['/opt/hpo/venv-ci/bin/python3', './tools/audit/archscore/planted/perturb/B4a_inplace_write_shared_dict.py', '/tmp/archscore-case-4fe3hzee/tree']' returned non
VERDICT: INCOMPLETE
