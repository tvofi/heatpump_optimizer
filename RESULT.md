head=e29a41435b10ac2f4ebd01133770ed630cb1550e
target=HEAD
main=659aa761a9d82437857193287e2270798c9fe431
merged-tree=a0cdbf3aa2e5ec6861e8fc58c93dac7505a8c728
scope=closures-only (all other checks at this head are GitHub's: every job GitHub has finished at this head; only tests / closures is asked of you)
closure-scope case=full scripts=0
pip install rc=0
host_probe rc=0
strace install rc=0
derive_closures rc=0
closure-check rc=1
closure-no-copies rc=0
VERDICT: FAIL

Planned commands: pip install, host_probe, strace install, derive_closures --record-only (full), closure check, closure no-copies.
--- check rc=1, last 60 lines (box paths replaced)
    | INERT READS UNDER-APPROXIMATED: a recording opened an INERT file the
    |   committed `inert_reads` does not list for it; the merge fast path
    |   would treat a change to it as unread (R9-F10.9d). Re-derive:
    |   ./tests/derive_closures.sh --single <script>
    |     tests/class_ratchet.py: dev/audit/rca/r12-friction-keys/posted_verdicts.py
    |     tests/entities.py: dev/audit/config/bugclasses.json
    |     tests/entities.py: dev/governance/config/policy_known_bad.json
