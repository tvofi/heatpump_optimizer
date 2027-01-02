Fix review: merge dd7d0225f3834f476b8d239ab1398586b1ef147a

# review-r13-seam-lifecycle-final

No blocking finding. Judged: the two commits alone, base `cc70539329`. It holds only once R13-REPLAY-HOME has merged.

## Notes, none blocks
1. `store.py`, `async_wait_for_read`: with `while` made `if`, a save goes early when the older of two reads lands first. `features_surface`, `features_dhw`, `features_inputs`, `finite_boundary` and `manual_plan` stay green; the code is right (base early in the other order, head in neither). The check lands the newer read first only; add the other order.
   Carry: R12-LEDGERED-SURVIVORS
2. Hybrid house cut in mid-solve: the time after that cycle's reads is not booked when under 3 minutes (`pairs_interval`). Cut 20 s in: 2.542 kWh, other houses 2.550. Base 2.242 on a reload; 2.550 at a stop if its cycle still ends.
   Carry: R13-HYBRID-SOURCE
3. `_close_books`: an exception while booking skips the save of totals and heartbeat too. Seen only with a cut of exactly zero length on a frozen clock; one microsecond is enough to book. The base made no such save.
   Carry: R13-HUB-SPLIT
4. A payment that removes code: `keep_last_saves` asks `room_source.configured`, which `persist_room_source` asks itself. Without it `coord_footprint` is 2096, not 2097, and `features_surface` passes. The body's reason for the rest is right: no release booked this interval before, and no larger payment was found.
   Carry: R13-HUB-SPLIT
5. Accuracy store: the refusal's argument is not whole. Nothing awaits before the save, but an unload can cancel the save in its write: on Home Assistant 2026.12.4's own store 38 of 40 such saves were lost. The cost is one interval's sample, as at the base.
   Carry: dismissed: milliseconds wide and unchanged from the base
6. The last saves started before the cancelled work has ended: five suites stay green, 12 cells of a control house identical.
   Carry: dismissed: no difference found in any output

## Ends of a run (kWh after 1.7 h at 1.5 kW; 2.55 is right)
- Houses: one zone; two zones with valve; no meter; no hot water; pump control; hybrid. Idle, mid-solve, mid-save, mid-replay; reload, two reloads, stop, kill.
- Reload when idle: base 2.25, head 2.55; no meter 1.245 and 1.445. Nothing booked twice. A kill loses the open interval at both ends. A replay of 6 s: unload 2.5 s, interval unbooked, totals and heartbeat saved. Real worker, cut in mid-solve: unload 0.46 s, booked.
- Commands at the end and at the next set-up: identical at both ends, also in a frost hold, a disinfection run, Off and Boost, and at a removal with new set-up; no save after the removal.
- Full disk: same commands, old files stay. Each save hanging 4 s: reload 32 s base, 29 s head; stop 12 s base, 5 s head.
- Until the first solve: after a reload the old plan, now marked; after a restart no plan, marked. Base: no mark after a reload.
- v12.0.0 to head and back: all stores read; beside base and back, only the cut 12 minutes differ (energy 5 leaves, ledger 25; nine stores equal). v12.0.0 itself run in three of the houses (one zone, control, hybrid) books and commands as the base: none is worse off than there.
- Home Assistant 2026.12.4 itself: a save in a shutdown job is on disk before the stop event; a job that unhooks itself hides the next one, which the head avoids.

## Refused suspicions
Duty switch: holds, a failed save stays dirty. Accuracy store: note 5. Legionella hold: holds, `legionella.py` states it, and the run itself resumes. Methods: holds, `publish` and `publish_config` go to the live context; clobbered 1, 0.

## Harnesses, base then head
stale_step 2, 0; solves in set-up 1, 0; unguarded_seams 4, 0; race_failures 2, 0; pool gaps 3, 0; gate leak 5, 0. `h_m2_races` does not fit the new signature here; the first reviewer's 1, 0 at `02794f2b06` stands.
Mutants of mine: 13, 11 killed; notes 1 and 6 are the others.
At this head: `entities.py` rc 0, `doc_claims.py` 493 passed, `features_surface.py` 1519 passed. Body lint: 0 errors, red history not read here.

## Trial join
- Write door: no conflict. Main `496db1b2b4`: no conflict.
- Hold ledger: `__init__.py`, keep `keep_last_saves(coordinator)` and the ledger's comment; `docs/architecture.md`, its list with `entry_tasks` after `entity`. `features_actuation`, `features_cycle` and `features_surface` pass joined, the last once main's own check of #5143 seeds `dropped`, not the `night_before` the ledger removes.
  Carry: R13-SEAM-HOLD-LEDGER

Docs: old plan marked after a reload, interval booked at an end, fan flag silent for an hour | reload, restart, unload, interval, booked, fan convector, hourly | none false; strings say "cannot be read", which covers the fan flag
Does this change what a home has or does? A repair only; two attributes beside the plan and the fan flag's age limit are all a home can notice.
Decided in the owner's place: nothing.
