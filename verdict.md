Fix review: blocked e9977fa8baa7863387076139b29b58f12a2636d4 architecture-unsound: the card sends set_boost with no entry_id when configEntryId fails, which boosts every loaded entry; the design requires every call to carry entry_id

bus-nonce: 982761e26148a1a336ae0a73a3069efe

Round: first verdict on verdict/3998. The packet's scope line reads `full`, because no verdict names the reviewed head c3642149271086f38ede7db6b5c655dd4ac26e4c. This is a full review at e9977fa8baa7863387076139b29b58f12a2636d4.

## Block

- `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` `BoostStrip.press` builds the call data as `...(entryId ? { entry_id: entryId } : {})`. `configEntryId(host)` returns `null` from its `catch` (a failed `config/entity_registry/get`) and also when the registry entry has no `config_entry_id`. In either case the pill, `+1 h` or `Stop` is sent with no `entry_id`. The service's documented meaning for that (strings.json `set_boost.fields.entry_id`: "Omit to apply to all of them"; `services._loaded_entries(hass, None)`) is every loaded entry. On a multi-entry install, one card's 8 h pill therefore boosts every heat pump at nameplate power for eight hours, and one card's Stop cancels every entry's boost. The approved design df6ea6e208 section 3 says "Every call sends `entry_id` from `configEntryId`". The code departs from it on the null branch, and no check reads that branch.
  - Measured with `ev/probe_entry_id.txt`. Card probe (callWS rejecting, 480 pill): `set_boost data: [{"channel":"dhw","duration":480}]`, while `ALL CARD CHECKS PASSED`. Service probe (two loaded entries, no entry_id, space 480): both `tank` and `tankless` hold an `8:00:00` space boost.
  - Owed: the card must fail closed. With no entry id it makes no call and shows a translated refusal in the row (clearing "starting"), or it does something equivalent that never reaches the all-entries arm. A `tests/card.mjs` check must drive a rejecting `callWS` and assert that no `set_boost` call is made. A mutant restoring the spread must turn that check red.
- Same pass, same file family: `services._boost_minutes` turns a coerced `nan` or `inf` minute value into an uncaught `ValueError` or `OverflowError` (`timedelta(minutes=nan)`, `ev/reviewer_mutants.txt`), not the translated `boost_invalid_duration` that the body says every out-of-range value receives ("10 and 500 minutes are refused, translated, before any write"). No write happens, so this alone would not block. Fix it in the same round with a finite check before `timedelta`, pinned by a check that sends `duration: "nan"`.

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main e9977fa8baa7863387076139b29b58f12a2636d4` rc 0, tree 51be156c3b (`ev/merge_tree.txt`): no conflict.
- RESULT role drift: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- RESULT VERSION, the manifest version and RELEASE_NOTES.md are untouched in the three-dot diff from 45adde4a60.
- RESULT body figures re-taken at e9977fa8baa7863387076139b29b58f12a2636d4, all equal to the body: `tests/boost_duration.py` `ALL 48 BOOST DURATION CHECKS PASSED`; `tests/block_duty.py` `ALL 161`; `tests/boost_drift_replay.py` `ALL 46`; `plan_view.py && card.mjs` `ALL CARD CHECKS PASSED`; `card_drift.mjs 45adde4a60` `6 state(s) moved and claimed, 44 identical`. All six moved states are claimed in `tests/golden/card_claimed_drift.txt`, and no claim is unmoved. `boost_duration_mutants.py` `MUTANTS: as expected` rc 0. The files are in `ev/`.
- RESULT reviewer mutants, beyond the driver (`ev/reviewer_mutants.txt`): the default-length fallback, the store's `hours` upper bound and the settle tail's `ahead_h` were each killed by `tests/boost_duration.py`.
- RESULT class: the design's section 5 enumeration grep at the head returns only sites that section 5 dispositions. No open seam.
- Tail walk `dev/audit/harnesses/boost_press_tail_walk.py` was started at the head and had not finished after more than 30 minutes on this machine. Its BOUND, NULL CONTROL and PERTURBATION figures are not re-derived here. The partial log is `ev/tail_walk_head.txt`. The block does not turn on it.
- CI at verdict (`ev/checks.txt`, `ev/classify_poll.txt`): `merge_train.py classify` read WAIT (`pending: gate red: none`) on every run since 16:19Z. `tests / mutation`, `tests / closures`, `tests / coverage` and `tests / arch-instrument` are still in progress. `budget-raise-gate` is red and awaits the owner's review of the raise. A blocked verdict does not wait on CI.
