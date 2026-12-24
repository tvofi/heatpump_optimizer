head=a0fcecb386756d1ebf08e13d0d79550722095b0c
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=8/12
state=complete
written=6
survivors=0

Command run (rc 0): PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 3 --shard 8/12
Planned commands: 1 of 1 run, rc=0. VERDICT: PASS

Survivors (unpinned after the run): none. The six new sites were each killed and pinned under killed_by.
The 'survived' lines in run.log are null-control mutants, which are expected to survive and are not survivors of a mutant.
LAZY AND NEVER RUN / DEFERRED lines name drivers whose baseline was not read by any verdict; recorded as inherited output.

VERDICT: PASS
