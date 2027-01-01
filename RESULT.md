INCOMPLETE: review of f18e685fe34e39622ea273a71079d103f9166a6f; points 1-9 settled, scoped gate and mutation table running

1. Finder's harness, both ends: clobbered_savers 10 at f7caa76e, 2 at the head; the 2 left are also 2 at both ends with the load finished before the save starts.
2. Reviewer's race probe: 11 savers lose stored state at the base, 0 at the head.
3. Restart in the middle, unload with reads that never end, reads that raise: disk intact at the head, nothing hangs.
4. Documents saved by v12.0.0, five refreshes over the first hour, unload, next boot: base and head equal.
5. 17 reviewer's mutants: 16 killed by tests/features_cycle.py, 1 survivor (boost.persist's own lambda).
