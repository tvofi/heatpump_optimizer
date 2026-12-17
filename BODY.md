Production defect, reported from a live install on v10.4.16 (R11-OWNER-MONTHLY-SAVINGS-UNAVAILABLE): the monthly savings sensor was unavailable with no attributes, for weeks and across restarts, although the ledger held the open month's savings lines.

**Cause.** `MonthlySavingsSensor` went unavailable whenever the open month stated no saving (D8-s1-03, `_WaitsForEvidenceMixin`, since v10.1.5). Home Assistant drops an unavailable entity's attributes, so `waiting_for`, every closed month's row (`savings_months`) and every receipt (`receipts`) went with it. The card's Savings tab reads those attributes, so it rendered "no savings" for the closed months too. Before v10.3.0 the open month was withheld only for its first day (coverage) or rarely (`old_basis`, the meter floor). v10.3.0 (R11-OWNER-WOOD-COST-SAVING, owner ruling 2026-12-02) made a wood or hybrid month withhold its saving for the whole month in two cases: a single unpriced fuel hour, or a first booking made before the fuel basis existed. So a wood install upgrading mid-month, or one with no firewood price, lost the sensor until the month rolled over. The reported shape matches: wood-free lines but no `savings_fuel_wood` line. The `waiting_for` the sensor computed then (`open_month_coverage`) also named the wrong cause.

**What this does not change.** The withholding rules stay as ruled: a month on an old reference basis, under the meter floor, or with unpriced fuel still states no saving. The `basis` list on a receipt is its billed lines (`ledger.billed_total`), not the reference basis, so a month without an immersion line does not trip `old_basis`. Closed months' savings rows already persist for `KEEP_MONTHS`, beside their receipts. They were only hidden.

**Fix.** `ledger.savings_wait_reason(rows)` owns the rule: `None` with an open saving; otherwise the open row's cause (`old_basis`, `below_meter_floor`, `fuel_unpriced`), `open_month_coverage` with no open row yet, and `settled_savings_month` with no row at all. `MonthlySavingsSensor` leaves `_WaitsForEvidenceMixin`. It is available once the ledger publishes any row; its state is the open saving or unknown; its `waiting_for` is `savings_wait_reason`. A fresh install is unchanged: unavailable, `settled_savings_month`. The card already treats `unknown` plus `waiting_for` as waiting (`healthWaiting`, `advisorRow`). Its Health row now names the reason in all six languages (`health.savings_wait_<code>`) instead of "first month with a booked saving". README's row states the unknown state.

Alternatives considered:
- Keep the sensor unavailable and move the table to another entity. That needs a second entity for one table, and the reason would still be unreadable on this one.
- Freeze the savings row into the receipt at month close. That duplicates a row the ledger already keeps for the same 24 months, and it leaves the open month's reason hidden.
- State a saving with the fuel term omitted. That contradicts the 2026-12-02 ruling.

## Head

Measured at `1ed6627e793571028aa6708968cf4014a85fdc4d` on origin/main `99d5cea938fce3eb7836ee9f6c272274def7d642` (merge base), `2026-12-17T22:34:49Z`.

## Mutation proof

Killing check: `python3 dev/audit/harnesses/r11_monthly_savings_sensor.py`. It runs the `R11-MONTHLY-SAVINGS` block of `tests/entities.py` on the ledger's own rows, built from a synthetic store.

```
PROOF custom_components/heatpump_optimizer/sensor.py:528 LINE_REVERT: killed by dev/audit/harnesses/r11_monthly_savings_sensor.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/ledger.py:721 GUARD_OFF: killed by dev/audit/harnesses/r11_monthly_savings_sensor.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/ledger.py:723 GUARD_OFF: killed by dev/audit/harnesses/r11_monthly_savings_sensor.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/ledger.py:725 GUARD_OFF: killed by dev/audit/harnesses/r11_monthly_savings_sensor.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/ledger.py:727 RETURN_DEL: killed by dev/audit/harnesses/r11_monthly_savings_sensor.py, which the diff changed; green on the head and on an inert edit
```

These two mutants are added lines that `--probe` does not draw. I mutated each by hand and ran the same command:
- `ledger.py` `savings_wait_reason`'s open-row predicate `and` -> `or`: `RESULT checks=8 failed=6`.
- `sensor.py` `MonthlySavingsSensor.available` `and` -> `or`: `RESULT checks=8 failed=1` (fresh install).

Card: `healthWaitingWhy`'s savings branch disabled (`if (false && SAVINGS_WAIT_CODES.includes(code))`): `node tests/card.mjs` exits 1, failing the four checks `the savings learning row names its wait reason (<code>)`.

## Null control

The merge base, measured with the same harness on a `git archive` of its `custom_components`: `python3 dev/audit/harnesses/r11_monthly_savings_sensor.py <base>/custom_components` exits 1. The block's own text at base production (before `savings_wait_reason` was referenced) read 6 FAIL and 1 ok, the unchanged-basis control:
- 5 withheld open months: `available False`, `waiting_for 'open_month_coverage'`. The rows were present and the closed month's saving was stated.
- the rollover, with only a closed month: unavailable.

Controls holding at both ends:
- the unchanged basis states a positive open saving, identical after a store round trip (`MonthlyLedger.from_dict(as_dict())`);
- a basis change between months withholds only the old month, and the open saving equals the unchanged store's;
- a fresh install is unavailable with `settled_savings_month`;
- the goldens' `"waiting_for": "settled_savings_month"` (fresh installs) is unchanged: `GOLDEN_MODE=drift` via `tests/golden.py`, in scope, exit 0.

## Figures

- `python3 dev/audit/harnesses/r11_monthly_savings_sensor.py` at the head: `RESULT checks=8 failed=0`. On a `git archive` of the merge base's `custom_components`: exit 1.
- `node tests/card.mjs`: exit 0, with the four `savings learning row names its wait reason` checks ok. Under the card mutant above: exit 1, those 4 FAIL.
- Scoped gate: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` reads `MODE: SCOPED -- 32 script(s) run, 10 scoped out`. I ran each script in `scope.run` with `PYTHONPATH=tests/hastub`. Every script exits 0. That includes `tests/entities.py`, `tests/features.py`, `tests/card.mjs`, `tests/golden.py`, `tests/structure.py` and `tests/harness_headers.py`. `tests/entities.py` prints its planted detector controls' `FAIL` lines, the same set as at the merge base, and exits 0. `tests/card_browser.mjs`, run by hand with `NODE_PATH=/opt/node22/lib/node_modules PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`, exits 0 with no `FAIL`.
- `python3 tests/structure.py`: every budget ok. `module_excess_loc` sits at its cap. The first cut put the reason rule in `sensor.py` (+16 over); moving it into `ledger.savings_wait_reason` paid for it, because `ledger.py` is under the 2000-line module cap.
- `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)`: `Architecture score: dS +0.0000 NULL`.
- D12 matrix. Each row is one check in the `R11-MONTHLY-SAVINGS` block, which drives `ledger.savings_months` and then the sensor.

| secondary heat | open month | expected | tested |
|---|---|---|---|
| wood | first booking before the fuel basis | available, unknown, `fuel_unpriced`, closed row stated | yes |
| wood | an unpriced fire hour | available, unknown, `fuel_unpriced` | yes |
| wood | priced (no fire) | state = open saving, same after restart | yes |
| wood | closed month on an old basis, open month current | open saving unchanged, closed row `old_basis` | yes |
| hybrid | an unpriced hybrid hour | available, unknown, `fuel_unpriced` | yes |
| none | old reference basis | available, unknown, `old_basis` | yes |
| none | under the meter floor | available, unknown, `below_meter_floor` | yes |
| none | priced | state = open saving | yes |
| any | only a closed month (rollover) | available, unknown, `open_month_coverage` | yes |
| any | no row (fresh install) | unavailable, `settled_savings_month` | yes |

Every other axis (buffer, mixing valve, DHW, zones, emitters, cooling, control surface, optional sensors) reaches this sensor only through the published rows. The sensor and `savings_wait_reason` read the rows' fields alone: `estimated`, `savings_sek`, `old_basis` and `below_meter_floor`.

## Red checks

- `tests / mutation`: predicted red on the six added sites below until `mutation-autofix` pins them. Each is already killed by `dev/audit/harnesses/r11_monthly_savings_sensor.py` (Mutation proof). Cheaper detector: none is owed. `ci_predict.py` already predicts this red locally in about a second; the pins themselves are written by the autofix lane `ci-autofix.md` assigns.

## Unpinned sites

`mutation-autofix` pins each one (its lane mutates `custom_components/`). Each is already killed by `dev/audit/harnesses/r11_monthly_savings_sensor.py`:
- custom_components/heatpump_optimizer/ledger.py:720 BOOLOP: pinned by `mutation-autofix`. Killed by hand (`and` -> `or`: `RESULT checks=8 failed=6`).
- custom_components/heatpump_optimizer/ledger.py:721 GUARD_OFF: pinned by `mutation-autofix`. PROOF above.
- custom_components/heatpump_optimizer/ledger.py:723 GUARD_OFF: pinned by `mutation-autofix`. PROOF above.
- custom_components/heatpump_optimizer/ledger.py:725 GUARD_OFF: pinned by `mutation-autofix`. PROOF above.
- custom_components/heatpump_optimizer/ledger.py:727 RETURN_DEL: pinned by `mutation-autofix`. PROOF above.
- custom_components/heatpump_optimizer/sensor.py:554 BOOLOP: pinned by `mutation-autofix`. Killed by hand (`and` -> `or`: `RESULT checks=8 failed=1`, the fresh install).

Two pins under `tests/mutation_ledger/killed_by/sensor.py/` named lines of the old `MonthlySavingsSensor._waiting_for` (`GUARD_OFF fecd4a3e`, `RETURN_DEL fd57f30a`). `ci_predict.py` read them as STALE PIN reds, and I deleted both by hand, as it directs.

## Root cause

The defect reached releases v10.3.0 through v10.4.16.
- **Cause.** Two correct-looking changes compose. D8-s1-03 (v10.1.5) made a waiting sensor unavailable. That is the right shape for a sensor whose attributes describe only the missing value. This sensor's attributes are the table and receipts of every closed month. R11-OWNER-WOOD-COST-SAVING (v10.3.0) then turned withholding from a one-day transient into a month-long state on wood and hybrid installs.
- **Process state (d).** The process was sound when D8-s1-03 landed, and its precondition changed underneath it. The waits-for-evidence census pinned "available only with a value" on the empty, default and rich payloads. None of those holds a withheld open row beside closed rows, and nothing recorded that this sensor's attributes outlive its value.
- **Countermeasure.** The `R11-MONTHLY-SAVINGS` block builds its rows from a real `MonthlyLedger` across the withholding causes and asserts that the closed rows stay readable. It is demonstrated failing at the base and passing at the head (Null control). A broader barrier would be a census of every waiting sensor whose attributes carry data beyond the missing value. Cost test: the codebase has six such waiting sensors, and none carries a multi-month table, so the census would guard no other instance today. I record no further countermeasure.

## Forward-carry

none

## Friction

- fixer-pin-killed: contradiction: the batch's standing terms ask the seat to run `python3 tests/mutation_table.py --pin-killed --base origin/main` before the handoff. `fixer.md` step 2 says `--pin-killed` is `ci-autofix.md`'s. I started it and stopped it after about 70 minutes: it was still on its per-driver baselines (`tests/features.py` 1058 s, `tests/entities.py` 1149 s) and had pinned nothing. The six sites are killed by the in-tree harness (Mutation proof), so `mutation-autofix` pins them on the pull request. Carry: dismissed: the role contract assigns the pins to `mutation-autofix`, which covers them on the pull request

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
