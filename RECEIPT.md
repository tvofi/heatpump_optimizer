# prepr receipt: prepr-r12-owner-ci-fastpath-v2

- rc=1
- commit=3b5ab7087bc4896aefd09a93d06d491a83ddd6df
- tree=7bb3a96a4670cd757f6c7a234c75bd2f89b41d65
- receipt_ref=none

## PRE-PR summary line

```text
PRE-PR: 3b5ab7087bc4896aefd09a93d06d491a83ddd6df 00000000000000000002000010000000000 elapsed=6021s
```

## Verbatim REFUSE / FAIL lines

```text
  REFUSE   self-test              [1769s] 607 passed, 1 failed
  FAIL and the result line carries the run's elapsed read from the clock: SECONDS set to 1000 before summary_end prints 1000 or 1001, so a constant fails (got 1, wanted 0) 
           PREDICT tests / closures SELF-TEST READS UNDER-SCOPED tests/entities.py: tools/ci/fixtures/gate_requeued_needs_runs.json (its run of tools/ci/prelude.py's self-test, recorded by closure._exec_record)
  REFUSE   ci predict             [2665s] CI PREDICT: 1 predicted red(s) on tests / closures against d7de0b05fb22 -- repair before the handoff; the lines above name each arm's repair
```
