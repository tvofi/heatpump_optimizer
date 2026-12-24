head=5bcef59e8fcbb3a20f0ae121fe00161b23eeb847
state=complete
written=1
survivors=0

One site, one script: custom_components/heatpump_optimizer/store.py:1367 GUARD_OFF, anchor
QuarantiningStore.async_wait_for_read GUARD_OFF 03c0e1aa. Line 1367 `if self._reads.latest is not None:` became `if False:`.
Run by hand on a copy of the head, not with mutation_table.py.

Mutant: tests/finite_boundary.py rc=1, 4 checks failed (mutant.log).
  FAIL a peek during a read waits for it, once (#1869)  [(True, 1001, "RuntimeError('heatpump_optimizer_peek: waited 1000 times for one read')")]
  FAIL a save during a read waits for it, once (D1-s2-74)  [(True, 1, 'landed')]
  FAIL a save from another task waits for the store's read in flight, and lands after it  [saves before the read landed=1 after=1]
  FAIL a task whose read has landed saves after another task's read in flight, not before it (#1869)  [saves before the read landed=1 after=1]

Control: the same script on the unchanged copy, same machine, right after: rc=0, 0 failed, all 164 checks passed (control.log).
A cloud box read the same at this head: ciproxy/pins-5bcef59e-store (0ab497395f), ciproxy-pins/run.log.
