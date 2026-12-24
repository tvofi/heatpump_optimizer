Fix review: merge b35b61aec71acb61f4c19dd84c965e8ba17d1db9

First review of R12-SEAM-money-scenario-hybrid-F, `handoff/r12-fix-money-hybrid-f`. Merge base `7e94959af0a127d22db05755fe12af788637afbf`. The body at `handoff-body/r12-fix-money-hybrid-f` names this head. Linux x86_64, 4 cores, Python 3.14.7, numpy 2.5.5.

## Merge with main

`git merge-tree --write-tree origin/main <head>` exits 0 at `8627b00d1a` and again at `9737753e8f`, to which main moved during the review. No conflict.

## D5 s2

`python3 -I tools/audit/check_scopes.py --repo . --ref HEAD`, run in a checkout of each tree so that each reads its own `scopes.json`:

| tree | s2 | s10 | D5 (cap 4500) |
|---|---|---|---|
| merge base `7e94959af0` | 4501 | 3827 | FAIL, s2 over |
| main `8627b00d1a` | 4505 | 3827 | FAIL, s2 over |
| main `9737753e8f` | 4505 | 3847 | FAIL, s2 over |
| this head | 4332 | 3999 | ok |
| merged with `8627b00d1a` | 4336 | 3999 | ok |
| merged with `9737753e8f` | 4336 | 4019 | ok |

The red is main's own: it stands at the merge base without this diff. This head does not inherit it, because its last commit moves `tools/release/**` from s2 to s10; merging it clears main. `scopes.json` is byte-identical to the one at `69b4891c` (same blob `9a573e7b3d`).

## Finder's harness

- D6-s4-01/cheap-hours-mean: `probes/en6.py` of `handoff/audit-r12-find-d6-s4`. Merge base, unmodified: `score.driver_cheap_hours` and `score.driver_dear_hours` misleads=1 each, 6.0 kWh on the other side of the mean; controls 0. At the head the unmodified probe stops on its own assertion, which reads the removed `kwh_lo` key. With only its split oracle changed by me to the day mean and the `bought` book: misleads=0 for both, 0.0 kWh on the other side, controls 0, and the grade's text unchanged on the control day.
- D17-s2-01, D7-s3-06, D12-s1-03, D1-s3-75: no finder harness was found on origin. The readings below are from the fixer's test or from my own probes, and are named so.
  - D17-s2-01 (fixer's check, production line reverted): EUR on EUR and NOK on NOK refused, SEK on EUR and SEK on NOK accepted, 4 of 4 wrong. Head: 0 wrong.
  - D7-s3-06 (my `ast` walk of the two modules): no unused top-level import at the head.
  - D12-s1-03 (my probe, every key of the three constant unit tables): 14 units, 0 unconverted.
  - D1-s3-75 (my probes): `wood_fuel_ready` over 7 not-a-number, infinite, huge, negative and zero prices, 0 accepted and 0 raising, 500 accepted; `simulate_wood_slots` over 5 litre and 4 price probes, 0 accepted and 0 raising, an ordinary 20 l fire accepted.

## Mutation proof

Run one exported tree per mutant, against the test the body names. All of these fail a named check: the revert of `scenario_offer.py:751`; `driving_grade.py` CMP_BOUND on the split, the CONST_SWAPs on `saved`, on the clamp and on the energy total; the `store.py` CONST_SWAP on the kWh floor. Also killed, of my own making: dropping `bought` on restore, booking in place, taking the total from the prices, splitting on the paid mean. Dropping the admission test ends the suite in an exception. The revert of the two import lines changes no behaviour. The driver's own list for this diff has 23 grade and store mutants, as the body says; I drove 5 of those 23 or their equivalents and did not re-run the rest.

Red first: with the merge base's `driving_grade.py` under the head's tests, 7 checks fail and the eighth raises on the missing key, which agrees with the body's eight.

## Attack

- 1500 random days (hourly and quarter-hourly, negative, flat, tiny and large prices, with and without a fee over spot, shuffled, restarted through JSON): merge base 369 order-dependent splits and 286 off an independent oracle; head 0 and 0. The grade, the sum of the drivers and the restart agree at both ends.
- Stored book: price keys `nan`, `inf`, `1e999`, empty and `True`, and cells that are booleans, text, null or infinite are each dropped alone.
- Setup step: declining, and a factor given after a refusal, both pass. Every other caller of `figure_currency` passes a merged config; no sibling passes an empty one.
- "running mean" in `custom_components/`: `ledger.py`, `tariff.py` and a covariance comment in `coordinator.py`; none is this class.

## Other checks

- Whole scripts run at the head: `features.py` 6487, `features_surface.py` 880, `config_flow_steps.py` 1045, `finite_boundary.py` 153, `doc_claims.py` 478 and `harness_headers.py` 112 checks, all passed. Merged with `8627b00d1a`: `features_surface.py` 880 and `config_flow_steps.py` 1045 passed.
- `env_drift.py --all 7e94959af0`: no unclaimed drift, no stale fixture, 57 scenarios. No claim file is touched.
- `tests/structure.py`: passes at the head and merged with `8627b00d1a`; no budget file is in the diff.
- `ci_predict.py --base 7e94959af0`: no red predicted.
- `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched. No card or SVG change, no actuator write.
- Not run by me: the full gate, the mutation table, the typing ruler and the architecture score.

## Notes

Note: harness: D17-s2-01, D7-s3-06, D12-s1-03 and D1-s3-75 have no committed finder harness that I could find on origin; the fixer's check pins the first in the suite.
Carry: dismissed: the behaviour fix is pinned by config_flow_steps.py

Note: harness: the finder's `en6.py` asserts on the removed `kwh_lo` key, so it stops at any tree holding this fix; a later re-run must read the split from `bought`.
Carry: dismissed: an archived probe outside the tree

Note: test-strength: replacing the day mean in the split by the constant 1.5 survives `features_surface.py`, since every test price lies on the same side of both. It is no operator of the mutation driver, and the running mean and the paid mean are both killed.
Carry: dismissed: not a drawn mutant

Note: robustness: `store.admitted` raises on an integer too large for a float, and `_stored_bought` calls it unguarded, as `restore` already did for the drivers. `_sanitize` nulls such a cell in the store's own load before either sees it, so no stored file reaches it.
Carry: dismissed: unreachable behind the store's load boundary
