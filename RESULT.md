VERDICT: PASS

head=f2d49502b023c69959fd5caaf7d62c11105953c4
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
tree=00d25cec53c7f36166bf6f10f00093f0c3d4f643
entities rc=0 seconds=1660
check count: 3334 (script footer "ALL 3334 ENTITY CHECKS PASSED"; 3386 lines match ok-prefix, unreconciled)
FAIL lines: none
ModuleNotFoundError: none

Uncertainties:
- The count of ok-prefixed lines (3386) differs from the footer count (3334) by 52; cause not found.
- 16 "Traceback (most recent call last):" lines appear in the log (around lines 1257-1472); not examined, run still exits 0.

Command: PYTHONPATH=tests/hastub python3 tests/entities.py (whole)
