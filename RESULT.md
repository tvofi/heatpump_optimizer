batch=a19c1343a92f5416c3eb996dfde7bcd195866e54

## Diff
```
diff --git a/tests/harness_headers.py b/tests/harness_headers.py
index f90ec48eee..ba50c9d1d3 100644
--- a/tests/harness_headers.py
+++ b/tests/harness_headers.py
@@ -474,7 +474,7 @@ def inline_scan() -> int:
 # pins to "1" via setdefault before any numeric or production import, and every
 # script measuring CPU time or memory emits RESULT lines including thread_factor.
 # Frozen baseline files that predated this check are grandfathered per exact
-# defect key in LEGACY_CONTRACT_EXEMPT; fixing or removing a file without
+# defect key in LEGACY_CONTRACT_EXEMPT. Fixing or removing a file without
 # dropping its entry fails (stale exemption refusal), and no new file or new
 # defect class on an old file is exempted.
 THREAD_PINS = (
```

## Command
`PYTHONPATH=tests/hastub python3 tests/doc_claims.py > dc.log 2>&1; echo rc=$?`

rc=rc=0

## Summary line
ALL 478 checks PASSED

## FAIL lines
None. The only lines containing the word FAIL are "ok" checks whose descriptions mention "no FAIL line".

VERDICT: PASS
