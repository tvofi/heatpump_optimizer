# RESULT: tests/structure.py on round-12 batch C and batch D heads

VERDICT: PART-PASS structure.py head C (rc 0); head D rc 2, module_excess_loc improved by 2 and not yet recorded (not a rule failure)

Planned commands (all run, all with PYTHONPATH=tests/hastub, python 3.14.7, numpy 2.5.5):
- git fetch --unshallow --tags origin: rc 0 (history full; main base 6f2a57ea021bb4e11cbdec687351f96efcf7078d present)
- structure.py on head C 2566b9b875c265c57adfe1d76c4a1964a90e7d49: rc 0
- structure.py on head D de410bd70be92c4f931b5cb27d8686361d56e42a: rc 2

## Head C (2566b9b875c265c57adfe1d76c4a1964a90e7d49), rc 0
- Ratchet: STRUCTURE RATCHET PASSED. 24 ratchet metrics, all ok.
- Counting rules: ok 110 counting rules hold.
- Failed rules: none.
- Skipped rules: none printed.
- Log: ciproxy/structure-c2566b9b8-d410bd7/structure-C.log

## Head D (de410bd70be92c4f931b5cb27d8686361d56e42a), rc 2
- Counting rules: ok 110 counting rules hold.
- Ratchet: all 24 metrics ok (<= budget). One metric improved and not yet recorded:
  module_excess_loc, budget 20226, measured 20224, delta -2 (BETTER, lower is better).
- Exit 2 is the script's own "improved, not yet recorded" status, not a rule failure. The log's message is
  "Nothing here is a violation. Run the command above, commit the table with this change."
- Failed rules: none (no FAIL lines).
- Skipped rules: none printed.
- Log: ciproxy/structure-c2566b9b8-d410bd7/structure-D.log
- Note: the brief expected a red on module_excess_loc; the observed value is an improvement of 2 under budget, not an excess.
  Judged nothing, numbers recorded as printed.

## Numbers differing between C and D (as printed, not judged)
- max_class_loc: C 6860, D 6858
- duplication_copies: C 2, D 1
- in_function_copies: C 4, D 2
- seam_cut_total: C 404, D 402
- module_excess_loc: C 20242, D 20224
- class_excess_loc: C 15622, D 15605
- inherited_excess_loc: C 811, D 769

Logs: ciproxy/structure-c2566b9b8-d410bd7/structure-C.log, ciproxy/structure-c2566b9b8-d410bd7/structure-D.log
