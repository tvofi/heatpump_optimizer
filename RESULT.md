VERDICT: PASS
head=a0fcecb386756d1ebf08e13d0d79550722095b0c
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=9/12
state=complete
written=6
survivors=0
Command: PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 3 --shard 9/12 -> rc=0
Result: PIN KILLED: 7 pinned, 0 left unpinned. Null controls (NULL_COMMENT) survived as expected. Driver baselines for some drivers were deferred or lazy and never run, as the log states.
Known: 608 unpinned sites of 11139 candidates; 537 at the ratchet base. Inherited: none.
