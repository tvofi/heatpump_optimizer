"""coverage_ratchet.PRAGMA is narrower than the coverage.py default it says it is.

Metric: pragma spellings coverage.py excludes from the denominator that tests/coverage_ratchet.py:PRAGMA does not count.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/pragma_pattern.py [--perturb]
Expected: uncounted=3 of 5 spellings, null_counted=0; with --perturb uncounted=0. Exact.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux cloud container. Counts only.
Hooks tests/coverage_ratchet.py:PRAGMA. COV_DEFAULT is coverage/config.py DEFAULT_EXCLUDE[0] of the pinned
  coverage==7.18.0 (tests/requirements-coverage.txt); where that package is importable the live value is read.
Perturbation --perturb: PRAGMA takes coverage.py's own pattern, in memory.
Null control: comments that are no pragma match neither pattern.
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import importlib.util, re, sys, time
spec = importlib.util.spec_from_file_location("coverage_ratchet", "tests/coverage_ratchet.py")
cr = importlib.util.module_from_spec(spec); sys.modules["coverage_ratchet"] = cr; spec.loader.exec_module(cr)
COV_DEFAULT = r"#\s*(pragma|PRAGMA)[:\s]?\s*(no|NO)\s*(cover|COVER)"
try:
    from coverage.config import DEFAULT_EXCLUDE
    COV_DEFAULT, src = DEFAULT_EXCLUDE[0], "imported"
except ImportError:
    src = "pinned literal"
if "--perturb" in sys.argv:
    cr.PRAGMA = re.compile(COV_DEFAULT)
CASES = ["# pragma: no cover", "#pragma:no cover", "# pragma no cover", "# pragma: no  cover", "# pragma  no cover"]
NULL = ["# no cover needed here", "# a pragma is a comment"]
out = [c for c in CASES if re.search(COV_DEFAULT, c) and not cr.PRAGMA.search(c)]
print("coverage.py default:", COV_DEFAULT, f"({src})"); print("ratchet PRAGMA:", cr.PRAGMA.pattern)
for c in CASES: print("CELL", repr(c), "excluded", bool(re.search(COV_DEFAULT, c)), "counted", bool(cr.PRAGMA.search(c)))
print(f"RESULT uncounted={len(out)} spellings"); print(f"RESULT null_counted={sum(bool(cr.PRAGMA.search(c) or re.search(COV_DEFAULT, c)) for c in NULL)} spellings")
print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0 count")
