Four things on the money, scenario and hybrid modules:

- **The Driving grade's drivers** (carry `D6-s4-01/cheap-hours-mean`, medium). They are published as energy bought below and above *the day's mean price*, but each purchase was compared with the running mean at the moment it was booked, so the same energy at the same prices gave a different split depending on the order the prices came in. The day book now keeps the energy by the spot price it was bought at, and the close splits it on the mean of the whole day. The grade itself is unchanged.
- **The first setup's scenario currency check** (`D17-s2-01`, high). It compared the scenario entity with the instance's own currency, because the price entity chosen on the first page was not passed to it. On a EUR or NOK feed it refused the right entity and accepted one in SEK. It now reads the first page's answers.
- **Unused imports** (`D7-s3-06`, low): `timedelta` in `scenario_offer.py`, and `Sequence` in `hybrid_source.py`, which #4842 left behind.
- **Two findings that no longer reproduce** at the merge base, closed with the reading: `D12-s1-03` and `D1-s3-75`.

Group R12-SEAM-money-scenario-hybrid-F. The finding texts are those of `design-input/r12-finding-texts` at `50a5698172`; no issue is open for any of them.

Based on `origin/main`, not stacked: no open pull request changes a function this one changes. #4854 and #4859 touch `scenario_offer.py`, `hybrid_source.py`, `wood_fuel.py` or `store.py` elsewhere.

### Findings closed with the reading

- `D12-s1-03`: of the 14 listed power, energy and temperature units, 0 are left unconverted at the merge base (the finding read 4). #4842 routed `_scale_stat_value` through the `normalize_*` owners. `R12-SCEN-UNIT-1` in `tests/features_surface.py` pins it.
- `D1-s3-75`: of 10 not-a-number, infinite and huge price and litre probes on `wood_fuel_ready` and `simulate_wood_slots`, 0 are accepted or raise at the merge base (the finding read 10); an ordinary price and load are still accepted. The probes are this seat's own ten, as the finder's list is not in the text. The `#4503` check in `tests/features_inputs.py` pins the slot side, and `EntryConfig` reads the stored price through `finite_float`.

### Alternatives considered

- Compare with the forecast's day mean while booking: rejected. The grade is weighed against the realised, time-weighted mean, so the split would still rest on another number than the grade.
- Keep the running split and change the card's text to say so: rejected. A split that depends on the order of the hours is not a statement about the day.
- Keep every interval with its time: rejected. The split needs only the price, and energy by price is bounded by the number of distinct prices in the day.
- `D17-s2-01`, passing only the price keys of the first page: rejected. The options page passes the whole stored entry as `current`, and the setup step now does the same with what it has.

### Text

The sentences that describe the split (`docs/dashboard-card.md`, "energy bought below or above that day's mean price", and the card's `score.driver_cheap_hours` and `score.driver_dear_hours` in six languages) described the day mean already, so they are true now and stay as they are. The module text of `driving_grade.py` said "running mean" and is rewritten (`D6-s4-01`). No sentence of `D5-s4-10`, #4523, #4388 or #4527 is changed by this diff.

### Stored data

The ledger store's day book gains `score_day/bought` and loses `kwh_lo` and `sek_lo`. A day begun under the previous release has a total without prices: its grade is unaffected, and the part no price accounts for is published as `earlier_days` for that day. Downgrading is safe: the previous release reads only its own keys.

### D12 combination matrix

The diff reaches the axes price resolution, price sign, order of prices, metering, stored state, price source and currency. It reads no plant option, so hydronic layout, zones, hot water, wood, solar and pump type do not reach it.

| Axis | Row | Behaviour | Tested by |
|---|---|---|---|
| price resolution | hourly | split on the day mean | `features_surface.py`, "whatever order its prices came in" (dear last, dear first) |
| price resolution | quarter-hourly | the same split | the same check, quarters |
| price sign | paid negative hour | on the cheap side, SEK signed | "a paid negative-price hour" |
| price sign | free or negative day mean | no grade, no fold (unchanged) | `features.py`, the #908 checks |
| price at the mean | equal to the mean | dear side | "energy bought at exactly the day's mean price" |
| price missing | unpriced interval | not booked (unchanged) | `features.py`, the #2229 checks |
| metering | no energy booked | drivers at 0 | "an empty book splits a positive sample into zeros" |
| stored state | restart mid-day | as the unbroken day | "a day restarted half way" |
| stored state | previous release's book | grade kept, unpriced part is `earlier_days` | "a day begun under the previous release" |
| stored state | an unreadable price | costs that price alone | "an unreadable price in the stored book", `finite_boundary.py` |
| price source, first setup | entity feed in EUR, NOK or SEK, scenario entity in the same currency | accepted at factor 1 | `config_flow_steps.py`, "the setup step judges a scenario entity's currency" |
| price source, first setup | entity feed, scenario entity in another currency | refused at factor 1, accepted with a factor, on the same flow | the same check |
| price source, first setup | Tibber, no price entity | the instance's currency, as before | `config_flow_steps.py`, the existing `scenario_setup` checks |
| null control | every golden install | byte-identical to the merge base | `env_drift.py --all` |

## Head

b35b61aec71acb61f4c19dd84c965e8ba17d1db9 (measured against its merge base `7e94959af0a127d22db05755fe12af788637afbf`; `origin/main` stood at `fcaf97616798c9131a3a7b589566bb563748ab0b` at 2026-12-24T05:06Z and merges without conflict)

The last commit is `dev/audit/config/scopes.json` alone: D5 seat s10 takes `tools/release/**` from s2, because s2 holds 4501 of 4500 units on `main` already. The file is byte-identical to the one at `69b4891c` on `handoff/r12-fix-4843-scope`, as the orchestrator directed.

## Mutation proof

Failing test first, for the grade: eight of the ten new checks fail on the unfixed `driving_grade.py`, the first being `FAIL the Driving drivers split a day on the day's mean price, whatever order its prices came in`. The two that pass there are the null control and the check on a stored book whose prices are no map.

- `PROOF custom_components/heatpump_optimizer/driving_grade.py:120 CMP_BOUND: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` — `mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --cmd 'python3 tests/features_surface.py'`. This is the line that decides the side.
- `PROOF custom_components/heatpump_optimizer/scenario_offer.py:751 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit` — the same command with `--cmd 'python3 tests/config_flow_steps.py'`. This is the revert of the currency fix; the check was red on the unfixed step first.
- `custom_components/heatpump_optimizer/scenario_offer.py:6 LINE_REVERT` and `custom_components/heatpump_optimizer/hybrid_source.py:21 LINE_REVERT` put an unused import back and change no behaviour, so no check can kill them.
- All 23 mutants the grade fix draws die, its own `custom_components/heatpump_optimizer/driving_grade.py:106 LINE_REVERT` included. They were driven against the new section of `tests/features_surface.py` alone.

## Null control

- Defect, on four one-hour prices 1, 2, 3 and 6 (mean 3) with 3 kWh bought at 1 and 1 kWh at 6. Merge base: `cheap_hours` 0 and `dear_hours` +100 when the dear hour comes last, +200 and -100 when it comes first. Head: +200 and -100 in both orders and in quarter-hour steps. The grade is 100 throughout.
- `D17-s2-01`, four submissions of a scenario entity at factor 1 (EUR and SEK on a EUR feed, NOK and SEK on a NOK feed): 4 judged wrongly at the merge base, 0 at the head. Controls: a SEK feed judges a SEK and a EUR entity the same at both ends, and a stated factor is accepted at both ends.
- Buying flat through the same prices grades 0 with both drivers at 0, at the merge base and at the head.
- Goldens: every scenario is identical to the merge base, and no claim file is touched.

## Figures

- `ALL 880 FEATURE CHECKS (surface) PASSED` — `PYTHONPATH=tests/hastub python3 tests/features_surface.py`
- `ALL 153 FINITE BOUNDARY CHECKS PASSED` — `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`
- `ALL 1045 checks PASSED` — `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`
- `D7-s3-06`: 2 names imported and never read or re-exported at the merge base, 0 at the head — an `ast` walk of `custom_components/heatpump_optimizer/*.py` run by hand; three re-exports are left out
- A stored day of 100 distinct quarter-hour prices is 5071 bytes, against 122 at the merge base, and one `tally` at that size takes 5.9 µs against 4.9 µs; both are one run on one host — `driving_grade.tally` driven 100 times, then `json.dumps` and `timeit`
- `Architecture score: dS +0.0000 NULL` — `python3 tools/audit/archscore/score.py --diff origin/main`
- `STRUCTURE RATCHET PASSED`, no budget raised — `python3 tests/structure.py`
- `ALL 9 typing-ruler checks PASSED` — `python tests/typing_ruler.py --mypy` in a venv of `tests/requirements-typing.txt`
- Scoped gate, `MODE: SCOPED -- 33 script(s) run, 11 scoped out`: every script exits 0. `features.py`, `features_plan.py`, `card.mjs`, `card_drift.mjs`, `env_drift.py --all`, `arch_score_head.py`, `boost_drift_replay.py` and `plan_view.py` ran in the gate; its serial lane was then stopped and the scripts it had not reached were run one by one with the same environment. `golden.py` compares nothing in drift mode, where `env_drift.py --all` takes its place. The scripts ran one comment edit before the head; `doc_claims.py`, `features_surface.py`, `finite_boundary.py` and `harness_headers.py` ran on the head's tree — `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh`, then `PYTHONPATH=tests/hastub python3 tests/<script>.py`
- `CI PREDICT: no closures, fast, governance or instrument red predicted against 7e94959af0a1` — `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`
- Seams of the class: the one other running mean of a price, `ledger.py`'s monthly spot mean, is what its contract settles on; `tariff.py`'s is a power window — `git grep -n "running mean" -- custom_components/heatpump_optimizer`

## Unpinned sites

None left by the diff: four new sites, all pinned, killed by `tests/features_surface.py`. Five pins naming the replaced lines go — `python3 tests/mutation_table.py --pin-killed --base $(git merge-base origin/main HEAD)`

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
