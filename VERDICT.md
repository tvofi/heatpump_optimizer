Fix review: merge da253ec1f38a6422eb29eceaa6590088eb7403ce

bus-nonce: df23ffe83954b8842601a791390625dc

pending-ci: gate

Carried from 1a9285d3d9af805f185e58afab0afbb2e6dfa2af, which another reviewer gave merge (`probe/rev-4908-7d569606`). That review stands for the change itself; I read only this head's own commit. Nothing blocks on code, tests or harness.

**Merge after #4845**, whose head 0437a8e4b41f this one holds.

## This head: one commit

da253ec1f3, by the pins job, adds 17 files under `tests/mutation_ledger/killed_by/` and changes nothing else: 7 for `thermal_model.py` and 10 for `valve_store.py`. Each names source text that is in the module at this head. The anchors are all different and none is also listed as a survivor. The kills are the job's own measurement; I did not rerun them.

## The check list, read before publishing

At 1a9285d3d9af:

- `arch-score / arch-score`: four failures, because the body had no line for `coord_footprint`. The body has it now, and the newest run is a success.
- `tests / mutation`: failed on unpinned sites, 22 of them added by this change. This commit pins the killed ones. Whether any is left is for the run at this head to say.
- `tests / nightly-status`: main's own failed nightly lane, not a required check. `gate` is the aggregate.
- `tests / closures` had not ended.

At this head the checks have just started and none has failed.

## Notes

- Note: the earlier verdict's notes stand unchanged. Carry: dismissed: already carried by the verdict on 1a9285d3d9af
