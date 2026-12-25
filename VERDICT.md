Fix review: merge 2dd2457ef404e99734d8e8520c008e2f644f97ae
pending-ci: gate
bus-nonce: 37eb981c850f61631e1c7acfe03238f2

Delta over a077656d12704a9ab9fdadc1281d587965e509ce, whose verdict stands and is repeated below. One commit, two files, eight added lines, nothing removed; every other file is the same blob.

- `tests/closures.json`: `inert_reads` gains `process-card-dark.png`, `process-card-light.png`, `process-valves-dark.png` and `process-valves-light.png` under `docs/img/card/`. The four files exist. `closures` is unchanged, so no script's measured reach shrinks or grows.
- `tests/closure.py`: `INERT_EXCEPT` gains the same four names beside their siblings. The two lists have to agree: a file on the inert list that a test reads is refused at the merge of recordings. A change to one of these images now runs the suite that reads it.

It repairs the red `tests / closures` of a077656d: `tests/doc_claims.py` reads the four images and no list said so.

Run at this head: `closure.py selftest` 137 of 137, `closure.py canonical` and `closure.py no-copies` rc 0. Not run: `closure.py check` against a full set of recordings (the author reports it clean with `--partial` over the 40 recordings of run 51745658910), `tests/doc_claims.py`, `tests/entities.py` and the gate.

Red check at this head before signing: `tests / nightly-status` is red for main's own nightly run, which this change cannot reach, and it is not a required check. The concluded `gate` runs failed only because run 51761655292 was still being judged. The test shards, closures and coverage were still running, and the cloud record still lacks entities, class_ratchet and doc_claims, so the gate is owed.

# The verdict at a077656d12704a9ab9fdadc1281d587965e509ce

Delta over eb4b1b79e3d72e3a8eabb55c15faff223f73261f, whose verdict stands and is repeated below. Two commits:

- The merge of main 88b4b39842505cf7c2b084d1c38ee3a5de9623ee. Merging the two parents again gives the same tree, byte for byte, so nothing was put in by hand.
- One hunk in `tests/card.mjs`: the helper `line` strips tags until the text stops changing. It cures a code-scanning alert. The two places that call it get the same text as before for any answer without a tag inside a tag, and each pass that changes the text shortens it, so the loop ends. No product code changes, so the combination matrix carries.

Not run at this head: `tests/card.mjs` (its syntax was checked), `tests/mutation_table.py`, `tests/entities.py` and the gate. The author reported the mutation table clean against main 88b4b398, 474 against 474.

Red check at this head before signing: `tests / nightly-status` is red for main's own nightly run 51696732058 (its mutation-ledger-push job, head dc1c212), which this change cannot reach, and it is not a required check. The one concluded `gate` run failed only because the test run was still being judged. The test shards, closures and coverage were still running, so the gate is owed.

# The verdict at eb4b1b79e3d72e3a8eabb55c15faff223f73261f

The card batch, delta over 465dacbe4cae704274de1877fcc5067626e21b25, whose verdict stands for everything it judged. It lands after batch C: this history contains 45ac0e077e73bd0add8dd58543e7636a575f5288, the batch C head with the repaired integration lookup. The verdict at 89353a42082ee0e147c8254abe4f62db3a9b188d is replaced by this one: since then two merges of batch C, and the batch's own lines, ledger rows included, are unchanged.

## The delta

- Three merges bring batch C and main. The batch's own change against batch C, ledger rows apart, is the reviewed one line for line; what is gone from the comparison is release 11.0.8, which now lies in the base.
- One commit of its own, b3fc88a8: one check in `tests/block_duty.py` and one ledger row that names it. The check reads the real attribute of the optimizer's switch: the mode and the last solve's status, and nothing before the first refresh. No product code changes.

## Measured at 89353a42082ee0e147c8254abe4f62db3a9b188d, and carried

Since then only `scenario_offer.py` and `tests/features_surface.py` changed, both by batch C; the switch and its check did not.

- `tests/block_duty.py`: 286 of 286.
- With the guard off (`if False:` in `OptimizerEnableSwitch.extra_state_attributes`): 1 of 286 fails, the new check by name. So the row ce3645d2 names a script that kills it.

## Combination matrix

No production line changes in the delta, so no plan, actuator write or drawing can move in any row. The matrix of the verdict at 465dacbe carries.

## Not run here

- `tests/entities.py`, `tests/mutation_table.py`, `tests/card.mjs` at this head, and the gate. The author reported the mutation table clean against main 771c3df7 at the head before.
