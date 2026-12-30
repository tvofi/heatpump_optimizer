Fix review: changes needed fe8fa4f60fc878a3f49cb28bae8e34de30d080ef

Early version: finding 1 is measured and final; the rest of the report follows.

1. `store_schema.py:710` declares `work_dropped/*` but not its keys (`work_dropped/~`). Every debug row of a shortened plan is refused when the debug store loads. Written 24, kept after a restart 0 (base: 24 of 24). Houses: slow computers, whose plans are shortened. See `harness/store_e2e.py <tree>`. Repair: add `"work_dropped/~": _TEXT` and one check that a written row loads again.
   Carry: R12-OWNER-SLOW-DEVICE-FALLBACK
