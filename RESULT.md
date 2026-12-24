VERDICT: NOT KILLED

head=a0fcecb386756d1ebf08e13d0d79550722095b0c
target=refs/heads/ciproxy/pins-a0fcecb3-store1241
main=4230235afbe0edc4e69dd97d00a50e8d09b10683

Site: custom_components/heatpump_optimizer/store.py:1241 BOOLOP (skip-timed-out in tests/finite_boundary.py)

Command (no tracked file changed):
  PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 3 --timeout 3600 --shard 11/12

Outcome: the site was driven and timed out. The run logged `1 timed out` and the site stays UNPINNED.
No killed_by file was written, because no driver killed the mutant. Per-driver limit: 3600 s (--timeout).
Seconds for the timed-out run: not printed by the tool; the run's total wall clock was about 1 h 50 min (process time at finish).

Shard result: PIN KILLED: 5 pinned, 1 left unpinned (0 survived, 0 timed out other than the site, 0 skipped).
Pinned in this shard: coordinator.py:9183 CMP_BOUND, curve_learning.py:211 GUARD_OFF, dhw_learning.py:388 GUARD_OFF, flow_lift.py:154 CMP_BOUND (x2).
Null control (coordinator.py:419 NULL_COMMENT) survived every driver in play that ran.
Most drivers were LAZY AND NEVER RUN (every mutant run green, no verdict read their baseline); tests/stress.py and tests/harness_headers.py were DEFERRED.
Not reproduced: the per-site measurement the brief asked for. The shard run cannot isolate one site with this tool.

Inherited, not this PR: none stated.
