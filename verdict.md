Fix review: blocked b779d7ff06125550829c748155dcf24762bde539 class-open: the implausible-price warning is unlatched on scenario_savings.py:152 and :196 (no owner), 48 warnings over 24 cycles

PR: #4809 (`fix/r12-seam-money-tariff`, group `R12-SEAM-money-tariff`), round 6 by the body's count; the body carries `## Re-cut`.
Head: `b779d7ff06125550829c748155dcf24762bde539` (re-read live before publishing, unchanged; the body's `## Head` names it).
Prior verdict: `blocked 8b2ac2127f1a441c00908070c3539cce4f75722e tests-red` (`probe/rev-4809-8b2ac212`).
Merge base: `e24da1b7f0dc23ab69cd691a218c8cb5ba7afaea`. Scope: the delta from `8b2ac2127f`, read as this PR's own diff at both heads plus the resolution of each main merge.

## Blocking finding

1. **`custom_components/heatpump_optimizer/scenario_savings.py:152` and `:196`: the warning prior finding 1 asked to latch still repeats every cycle.**
   - `_keep_plausible_rows` now logs through `log_held(owner, ...)`, and `coordinator._fetch_tibber_prices` passes `owner=self.entry`. `_entity_price_check` (`prices_from_entity_attributes(...)`, `:152`) and `_resolve_entity_price` (`apply_price_adjustments(...)`, `:196`) pass no `owner`. `log_held` documents `None` as "logged every call", so nothing is latched there.
   - `resolve_live_price` is reached twice in a normal update cycle: `scenario_offer.pending_scenario_field` (`coordinator.py:9839`) and `scenario_offer.grid_view_bundle` (`coordinator.py:7890`).
   - Measured at the head, with those two functions called once each per cycle over 24 half-hour cycles, a scenario price entity in SEK/kWh publishing 24 hourly rows of which one is 5000:

     | input | scenario path, WARNING records | main feed through `pull_prices` with an owner |
     |---|---|---|
     | one row at 5000 | 48 | 1 |
     | no such row (null control) | 0 | 0 |

     The scenario price itself stays right (1.0, `ok`), so the defect is the log only: about 96 warnings a day at a 30-minute cycle for one persistent bad row.
   - This PR introduces it: `resolve_live_price` alone, same input, 24 calls: 0 warnings at the merge base, 24 at `8b2ac2127f`, 24 at this head.
   - `R10 N-log-flood barrier` in `tests/entities.py` passes because it counts direct `_LOGGER.warning` calls and does not read an ownerless `log_held`. The body does not name these two seams.
   - Condition to clear: the two scenario calls carry an owner that outlives the cycle and a latch key of their own (sharing `implausible_price_rows` would let the main feed's clearing call and the scenario's warning undo each other), with a check that drives repeated cycles through the scenario path: one WARNING, then none, then a clear. At `:152` the rows are judged before the currency factor and at `:196` after it; with one key for both, the second call clears what the first raised.
   - Harness: built by this reviewer, not the finder's. It imports the head's package on `tests/hastub`, attaches a root log handler, builds `EntryConfig.from_mapping({'scenario_savings_enabled': True, 'scenario_source': 'external_integration', 'scenario_entity': 'sensor.x'})`, stubs only the entity-registry exclusion list and the display currency in `scenario_offer`, and counts WARNING records.
   Carry: R12-SEAM-money-tariff

## Prior findings

1. `_keep_plausible_rows` unlatched warning: **resolved on the main feed, open on the scenario path** (above). `R10 N-log-flood barrier` passes in `tests/entities.py` at this head.
   Carry: R12-SEAM-money-tariff
2. `_PEAK_TIE_BAND` loaded outside its P2 owner: **resolved**. `_tie_blend` is the only reader and the registered owner. `P2 owners: peak_tie_rule` and the P2 null-control check both pass.
   Carry: dismissed: resolved here
3. `tests/features.py` `#216` recovery: **resolved**. The three five-poll checks pass under the frozen clock, with main's 0-ERROR rule kept.
   Carry: dismissed: resolved here
4. `tests/features.py` `#2233` empty days: **resolved**. The second fetch now runs 26 h in, past the held rows, and fails as the check wants; its good-fetch null control passes.
   Carry: dismissed: resolved here

Prior notes: `pr-body-red-checks` is answered in the body; `unused-local` (`seg_s` in `coverage`) is gone; `round-limit` is met by the re-cut.

## Delta verification

- Full scripts run here at the head, exit 0: `tests/entities.py`, `tests/features.py`, `tests/features_inputs.py` (175 checks), `tests/features_model.py` (336), `tests/features_cycle.py` (6), `tests/guard_pins.py` (625), `tests/structure.py` (`STRUCTURE RATCHET PASSED`).
- Mutation proof: every row this PR adds under `tests/mutation_ledger/` (54 rows, 57 source sites) was applied alone and driven by the script its row names: 57 of 57 killed, both unmutated baselines exit 0.
- Old head `8b2ac2127f` against this head, same seeded inputs: 18000 `peak_cost`, `peak_cost_smooth` and `peak_cost_batch` calls (30657 of 48000 values nonzero), 6000 `_window_thresholds` calls and 20000 `_plateau_aware_topk_sum` calls: 0 differing bits.
- `FeeRule.coverage`, 12000 intervals over naive, UTC and five IANA zones around their 2026 offset changes: largest old-to-new difference 2.2e-15. 2606 of them against an independent per-minute count with `FeeRule.applies`: 0 mismatches above 1e-9.
- Main merges: `8ab01a7bf6` resolves three conflicts (`coordinator._fetch_tibber_prices`, the `#216` block, the frozen line count), `642eeb25c5` one (`tests/features_inputs.py`, both blocks kept); `208b9bb460` and `b779d7ff06` carry no manual resolution. In `_fetch_tibber_prices` the coverage check as an `elif` keeps main's returned outage count.
- Hygiene: `env_drift.py --claims-only` against the merge base ok; `features_freeze.py --check` holds; `closure.py no-copies` ok; `ref_privacy.py --check` 0 refused. `VERSION`, the manifest, `RELEASE_NOTES.md` and `tests/golden` are untouched. Every structure and frozen-line budget the PR changes goes down. `git merge-tree` against `origin/main` is clean.

## Not verified here

- The finder's harnesses were not re-run in this delta round; the body's `archscore`, `stress.py` and timing figures were not re-derived.

## Notes

Note: ci-pending: at the last read no check on this head had failed, and `tests / fast` 1/4 to 4/4, `tests / mutation`, `tests / replay`, `tests / typing` and `gate` had not started.
Carry: dismissed: pending CI completion
Note: inherited-red: `tests/class_ratchet.py` exits 1 on `N-swallowed-failure` 56 above 54, identically at the merge base `e24da1b7f0`, as the body says.
Carry: #3784
Note: crash-kill: the pin for `_fetch_tibber_prices GUARD_OFF c2e79d53` dies on `AttributeError: 'FakeHass' object has no attribute 'issues'`, not on a named check. The mutant is killed, but by the stub.
Carry: dismissed: killed, stub detail only
Note: barrier-blind-spot: `R10 N-log-flood barrier` does not see a `log_held` whose owner is `None` by default, which is how the finding above passes it.
Carry: R12-SEAM-money-tariff

RESULT verdict=blocked
RESULT head=b779d7ff06125550829c748155dcf24762bde539
RESULT blocking_count=1
RESULT prior_findings_resolved=3 of 4
RESULT mutants_killed=57 of 57
