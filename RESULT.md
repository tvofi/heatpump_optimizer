head=a0fcecb386756d1ebf08e13d0d79550722095b0c
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
tree=0a5955766255dfd2919357b81a9924b1fad4dfff
job=ciproxy-4915-a0fcecb3-r-tail (batch A tail, read-only; planned commands below)

PLANNED:
closure.py check NOT RUN
closure no-copies rc=0
closure self-test rc=0
entities NOT RUN
guard_pins NOT RUN
policy_lint NOT RUN
class_ratchet NOT RUN
fold_ledger NOT RUN
wave-script NOT RUN
selftest-scope select NOT RUN
self-test beat_jobs NOT RUN
self-test body_push NOT RUN
self-test bus NOT RUN
self-test ci_probe NOT RUN
self-test cloud_dispatch NOT RUN
self-test content_guard NOT RUN
self-test handoff_push NOT RUN
self-test origin_scan NOT RUN
self-test pr_args NOT RUN
self-test ref_privacy NOT RUN
self-test roster_edit NOT RUN
self-test roster_sync NOT RUN
self-test state_docs NOT RUN
self-test token_ledger NOT RUN
self-test app_push NOT RUN
self-test stamp NOT RUN

DETAIL:
merge-driver setup rc=0
closure.py check NOT RUN: needs --in-dir of per-script recordings from the closures derive job, which this read-only seat does not produce

VERDICT: PART-PASS tail
