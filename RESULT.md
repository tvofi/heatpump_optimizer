head=a0fcecb386756d1ebf08e13d0d79550722095b0c
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
tree=0a5955766255dfd2919357b81a9924b1fad4dfff
job=ciproxy-4915-a0fcecb3-r-tail (batch A tail, read-only; planned commands below)

PLANNED:
closure.py check NOT RUN
closure no-copies rc=0
closure self-test rc=0
entities rc=0
guard_pins rc=0
policy_lint rc=0
class_ratchet rc=0
fold_ledger rc=0
wave-script rc=0
selftest-scope select rc=0
self-test beat_jobs rc=0
self-test body_push rc=0
self-test bus rc=0
self-test ci_probe rc=0
self-test cloud_dispatch rc=0
self-test content_guard rc=0
self-test handoff_push rc=0
self-test origin_scan rc=0
self-test pr_args rc=0
self-test ref_privacy rc=0
self-test roster_edit rc=0
self-test roster_sync rc=0
self-test state_docs rc=0
self-test token_ledger rc=0
self-test app_push rc=0
self-test stamp rc=0

DETAIL:
merge-driver setup rc=0
closure.py check NOT RUN: needs --in-dir of per-script recordings from the closures derive job, which this read-only seat does not produce
  wave step 00 'Restore the check source from the base commit' rc=0
  wave step 01 'Drive the wave script's branching' rc=0
  wave step 02 'Refuse two readers of one concept that disagree' rc=0
  wave step 03 'Show the agreement lane refusing each shape it exists to refuse' rc=0
  wave step 04 'Check the bug-class register against the rounds in the tree' rc=0

VERDICT: PART-PASS tail
