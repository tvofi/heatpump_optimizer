# #4918 closures check, class_ratchet, doc_claims (q12 haiku, ciproxy-4918-459a8346-p-fe)

head=459a8346896673f7eb0c73476d1fce1da76ff1b0
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
merged-tree=2c60a02876e517c5e303e756b08d475a06b79a90
head-tree=92f60494 (head alone; entities recording 1 ran on it, see below)

Planned commands, rc, seconds:
- head-entities-orphan rc=see logs/record-entities.log seconds=0
- merge-main rc=0 seconds=1
- record-entities rc=0 seconds=2680
- record-guard_pins rc=0 seconds=24
- closure-check rc=1 seconds=1
- class_ratchet rc=0 seconds=86
- doc_claims rc=0 seconds=312

Entities recording started on the head tree before the merge (orphaned by a driver restart; its output is logs2/ and rec/): see logs/record-entities.log.

VERDICT: FAIL
