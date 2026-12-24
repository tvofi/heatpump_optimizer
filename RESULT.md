# RESULT ciproxy-4888-9033fedd
head=9033feddf21fa6bd98c722fcf04b669869e7abe8
target=9033feddf21fa6bd98c722fcf04b669869e7abe8
main=9e8d9ab5f87b0ee0675a2e0323313b6158453bba
tree=a3ec6c8017941dd0d68bf5c2d59007b851a452aa
state=ran; merged tree is e669fed1e0409e09dcf254bf1af55030dbe47c63 (head merged with main)
## Commands and rc
fetch rc=0
fetch_main rc=0
fetch_pr rc=0
merge_driver rc=0
merge rc=0
gate rc=1
stress rc=0
structure rc=0
class_ratchet rc=0
policy_lint rc=0
brief_lint rc=0
closure_no_copies rc=0
mutation_table rc=0
finite_boundary not selected
claims_only rc=0
wave_script rc=0
agreement_py rc=0
agreement_mjs rc=0
agreement_selftest rc=0
fold_selftest rc=0
fold_check rc=0 (0 violation(s))
## FAIL lines
FAILED python3 tests/features.py (1601s) -- gate rc=1; the failing assertion is not in the lane logs, so none is quoted here
## Notes
UNRECORDED-BARRIER (N-instrument-locator from fold_ledger.py): not observed in this tree; fold_ledger check printed 0 violation(s), rc=0
run.sh stress lane was skipped by scope unless the diff touches stress; tests/stress.py was run separately (rc=0)
## Not run
finite_boundary: not selected by closure select
VERDICT: FAIL
Correction: the two previous RESULT.md commits on this ref carried wrong head, main and tree values; this commit replaces them.
