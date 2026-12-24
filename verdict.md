Fix review: merge 18316ac139aae34ba22847e37cf577de8c60dd02

pending-ci: gate

Batch C as a join. Each member has its own verdict; this one covers how they were put together, from c8956bdb86810df2b7aa41f28db7da1895f0adfe, whose three joints I read before and found sound, to this head. Nothing blocks on code, tests or harness.

## What is new since c8956bdb

- Batch A's closure entry and batch B at ae0c5f19 (merge verdict of its own): no production conflict. Four structure rows were set to what was measured.
- nzone-learner part 1 at 5da34abd (reviewed by another reviewer): one row, the frozen line count.
- cycle-lifecycle at 99b7ade1 (merge verdict of its own): six files resolved by hand, all read.
  - `early_cutoff.arm` gets both the interval in force and the entry's own `spawn`.
  - `async_backfill_entry` is cycle-lifecycle's, and asks the recorder for the units money-settlement asks for.
  - One check of money-settlement is removed with the task table it tested. Two backfills still cannot run side by side: the ledger is loaded once per run, from the constructor; the load is the only caller; it starts nothing once the entry is released; and the unload ends a running one.
  - Test sections and imports of both sides are kept.
- The last commit repairs two test lines that read the trust region from the coordinator, which nzone-learner part 1 had taken out. At 112aa719 the import failed when I ran it.

## Checked at this head

- Every name that any script in `tests/` takes from a production module was compared with the module as it loads. One is missing, `UNMETERED_POWER_FREEZE` in `tests/features_model.py`, and that line asks for it with `hasattr` first.
- No row of any `tests/*_budgets.json` stands above main 4230235a. Nine structure rows and the frozen line count are below it.

No test script was run at this head by me. `tests/structure.py` and `closure.py no-copies` passed at 112aa719 by the author's report.

## Notes

- Note: the unpinned mutation total is 1136 against a cap of 779, by the author's report, so `tests/entities.py` stays red until the pins are in. Carry: dismissed: the batch's own pin runs are queued
- Note: about ten audit harnesses under `dev/audit` still read the trust region from the coordinator. Carry: dismissed: the coordinator has placed them with nzone-learner part 2
