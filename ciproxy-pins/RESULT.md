head=5bcef59e8fcbb3a20f0ae121fe00161b23eeb847
state=partial
written=2
survivors=0
shard 6/8 rc=0: PIN KILLED, 1 pinned (store.py:1241 BOOLOP, in QuarantiningStore.async_peek), 0 left unpinned
shard 7/8 rc=0: PIN KILLED, 1 pinned (store.py:969 RETURN_DEL, killed by tests/debug_collect.py), 0 left unpinned
site b750e168 (async_peek BOOLOP): pinned by shard 6/8 at store.py:1241 (the printed line carries no site id; matched by location)
site 03c0e1aa (async_wait_for_read GUARD_OFF): NOT pinned by this run; shard 7/8 pinned store.py:969 RETURN_DEL instead. STOPPED per brief.
new killed_by files in the two stage commits: _flags_apart.RETURN_DEL.b22dddf7.json QuarantiningStore.async_peek.BOOLOP.b750e168.json
finite_boundary last lines:
  ok   a save waits for the load of its key whichever store object runs it, and for no other key's (D1-s2-74)
  ok   a non-finite price, fee or export price never reaches the solve's price series (#4708)
  ok   and that drive reaches the fee, the tail and its sigma, and refuses where no price covers now (#4708)

ALL 164 FINITE BOUNDARY CHECKS PASSED
DONE
