Fix review: blocked 9b1737721e70e5b8b0a98a4bd69ba80608e42673 class-open: store.peek beside the owner's failing read (coordinator._stored_fuse_advisor)

Round 1. Measured at caae4689662dfa20871d07952f6189991513ec95; the blocker was re-run at the live head above. Between the two lie a merge of main and the delivery row, `custom_components/` is identical, and `review_carry.py` prints CARRY.

## Blocking

**1. A peek that overlaps the owner's failing read lifts the block, and the next save overwrites the stored document (#4496).**
`store.peek` samples `unread = key in _UNREAD` before it awaits its read and puts that sample back afterwards. If the owner's own read is still in flight at the sample and then fails, the owner adds the key to `_UNREAD` and adopts its defaults. The peek's `finally` then discards the key. The body states the opposite: "A read that installs nothing (the fuse advisor's, a factory reset's) leaves the block as it found it, landed or failed". ADR-R12-003 decides "A failed read never writes".

The overlap is reachable. `_async_load_ledger` is spawned at construction and nothing awaits it before a solve, and `_maybe_run_fuse_advisor` peeks the same store instance in the solve cycle whenever `_fuse_advisor_at` is None. It needs a main fuse above 16 A and a ledger read that is still failing when the first solve ends (1.7 to 2.0 s after setup began on this host). A read error that takes seconds to surface does that.

`ev/peek_race_coord.py` runs the real entry setup, two refreshes and the coordinator's own ledger save. The stored month must survive:

| arm | base 96384820 | head | trial fix |
|---|---|---|---|
| late: the read fails after the advisor joined it | months_kept=0 | **months_kept=0, blocked=0** | months_kept=1, blocked=1 |
| early: the read fails before any solve (control) | 0 | 1, blocked=1 | 1, blocked=1 |
| ok: the read lands (control) | 1 | 1, blocked=0 | 1, blocked=0 |

`ev/peek_race.py` shows the same at the store alone, both with upstream's shared load future and with separate reads. The stub's Store has no shared future, so the harness models it. This is no regression, as the base loses the month in both failing arms, but the PR closes #4496 and this seam of it stays open.

The trial fix waits for the read in flight (`async_wait_for_read`) before the sample. That is the reviewer's perturbation, not a prescribed design. No arm of `tests/finite_boundary.py` runs two reads of one key at once, so the fix owes one. `peek` has one other caller, `_async_store_documents`; a reset reaches it only after `async_read_landed`, so that caller is not exposed at boot.
Carry: R12-SEAM-store

## What holds, each with its control (ev/lifecycle.txt, ev/finder.txt)

- Upgrade and downgrade: 15 documents written by either tree load in the other with setup ok, 0 failed cycles, 0 versions moved and 0 root keys lost. The v1 migrations harness reads silent_drop 68 to 0 and claimed_kept 61 to 0. The one WARNING on upgrade is the harness's own: the fault log's stamp is real time against the stub's pinned clock.
- Corrupt: a truncated or null document, or a list root, in each of 15 stores alone gives 0 bad setups. A list root is warned for 15 of 15; the healthy arm warns 0.
- Missing: setup ok, 0 failed cycles, 0 warnings.
- Load order: 12 seeded delays over all loads give one ledger state, all ok. That covers reads that land; the blocker is the failing case.
- Restart during a write: with every write raising before the rename, setup is ok and the disk is unchanged, and the next boot reaches the same result as an undisturbed one. Documents still holding a stamp ahead: 4 at the base, 1 at the head. The one is the opt-in debug recorder, where the stamps left are inside captured JSON text.
- Finder harnesses, base to head: missing_key setup_failed 2,2,2 to 0,0,0 and load_raised 2,2 to 0,0; tile_day_keys 18 to 0; boost rearmed 4 to 0 (control 0, 0); room rows closed 0 to 8 (control 8, 8); stores with a stamp ahead 9 to 1; versions_unwarned 4 to 0; ex3 1 to 0 and 0.0 to 6.0 days; ex2 24 to 0 hours; ex4 12 to 113 (null 113, 113); fuzz silent 218 to 174, all 174 in scenario_offer, which that harness never loads, as the body says.
- Mutation proof: the six mutants the body names are each killed, by the script the body names.
- `finite_boundary`, `features_model`, `features_surface`, `features_actuation` and `structure` pass; archscore dS +0.0000. No budget is raised; `VERSION`, the manifest, the notes and the claim files are untouched. The merge with main is clean.

Not run by this review: `env_drift.py --all`, `prev_release.py` (the v11.0.5 seed) and the full gate. The live head's CI was still queued when read, so no red was judged.

RESULT late.months_kept head=0 base=0 trial_fix=1
RESULT early.months_kept head=1 base=0 trial_fix=1
RESULT ok.months_kept head=1 base=1 trial_fix=1
