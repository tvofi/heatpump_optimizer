"""Harness: agy_cloud_dispatch.expected_return_refs on role arguments its REFUSE lines exist for.
RESULT <arm> -> <refs or REFUSE>  (key: whether a return-ref list is produced for an invalid dispatch)."""
import importlib.util, sys
spec = importlib.util.spec_from_file_location("acd", "tools/audit/seat/agy_cloud_dispatch.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
for arm, a in (("fixer (null)", ("fixer", "t", None, "", None)), ("reviewer with no --pr", ("reviewer", "t", None, "", None)),
               ("ci-runner with 7-char head", ("ci-runner", "t", 7, "", "abcdef1")), ("unknown role 'merger'", ("merger", "t", 7, "", "a" * 40))):
    try: r = M.expected_return_refs(*a)
    except SystemExit as e: r = "REFUSE"
    except Exception as e: r = f"crash {type(e).__name__}"
    print(f"RESULT {arm} -> {r}")
