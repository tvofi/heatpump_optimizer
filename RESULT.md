Fix review: merge b5e500ff45aba882c2a448da6e68a95e387a5326

Round 1. There is no pull request and no packet, so there is no `bus-nonce` line.

**It may be opened and merged.** The three card repairs are right, and none of the homes I drove reads something wrong that it read right before. The test catches both faults on main's card. It has gaps and some tight spots, listed below; none of them hides a wrong value in today's card that I could find.

## Blocking points

None.

## 1. Wrong values I planted

I planted 39 changes, one at a time, none of them the builder's own plants. "Unseen" means that all the new checks stay green.

| kind | reported | unseen |
|---|---|---|
| limits | quiet minimum 0.5; valve target maximum 40; tank floor constant 30; `${20 + 4}`; a ternary; a constant that is an expression; field without class or limits | a field made with `createElement`; `type=range` without quotes |
| limit or step left out | both red, but as a `TypeError` that names no line and ends the script (N3) | |
| what-if clamp | 24 as a constant | `Math.min(24, ..)` and a clamp through a variable are not seen as wrong; the check is red only because the builder's plant text is gone |
| fallback (comfort, 21) | 20; `?? 20`; `1 + 19`; destructuring default | 0; none at all; `Number.isFinite(v) ? v : 20`; `v !== null ? v : 20`; through a new helper `planOr(plan, name, 20)` |
| names | a typo through a new helper; a typo destructured; a template name | a name the plan sensor lacks, read through a helper over `attr` or through `attrsOf(planState(..))`; two names off the wrong entity; an entity suffix nobody has; `["attributes"]` in brackets |
| steps | quiet 0.03 and 0.05; comfort `any` | see "The step exception" |

One unseen fallback form is in the card today: line 18395, `Number.isFinite(frac) ? frac : 1`. Its value is right. Changed to 0.7 it stays green.

**The names left open: 73 of 93.** Only 20 names are compared with the plan sensor alone. The other 73 are compared with all entities together. Seven of those are Home Assistant's own or declared, so 66 published names are open, and 43 of the 66 are published by one class only. I checked the literal reads against their own entity by hand and found no wrong one today.

**Closing it is moderate work, not a few lines.** Only 4 reads have the entity's suffix right beside the name; for the rest the test must carry the suffix along as it follows the object. It must also learn Python's `|` between dicts first: it now reads four classes as publishing nothing (`ExternalHeatBinarySensor`, `HybridSourceSensor`, `ComfortWeightSensor`, `DHWHeavyDaySensor`). `block_ignored` passes only because a switch publishes the same name. I did not build this.

**The step exception.** The new test alone lets a wrong step through on a declared slider: comfort 0.25 and quiet 0.025 are not reported as wrong. `tests/card.mjs` stops them. I ran it with comfort 0.25, quiet 0.025 and hot water 0.25, and each failed "every slider can show a value stored between its old steps". So the exception hides no wrong step from the suite.

## 2. Innocent changes of the card

- **27 harmless edits: 10 pass, 17 go red.**
  - Pass: renaming `attrsOf`, `statAttrs`, `dhwHeatingNow`, `scoreAttributes` or `suffix`; moving a function; arrow to function; a temporary variable; comments; wrapped arguments.
  - Red in the "planted" check only (9): reordered attributes, a field on one line, a limit moved to a constant, renamed `clampNum`, `draft` or a tank constant. The plants are exact strings, and the message (`['a wrong limit']`) does not say that the text moved.
  - Red elsewhere (8): a second class after `wi-temp`; a constant equal to 0 as a limit; limits in an object; destructured, spread, `Object.keys` and looped reads; one nested template with a regular expression, which crashed the test (cause not found).
- **In practice it is quiet.** I ran the checks on the last 40 card versions on main, 22 to 31 December. In the 14 since 28 December no commit added a false alarm. The one new failure was the card of `812c03f1a3`, which was broken JavaScript (`node --check` refuses it). None of the plant strings I looked for disappeared in the 40. Versions before 28 December show about 80 reports, because the card then read attributes in forms the test does not follow.

That is a cost worth paying, with N2 as the cheap improvement.

## 3. The three repairs

- **26 for 24:** settings page, both service forms, slider and "try a degree" agree. No other 24 °C comfort limit is left in the card.
- **Tank heating:** base and head card, 124 plants, of which the flag shows on 102.

| home | head draws | against base |
|---|---|---|
| sensor on, tank heating | heating, 102 of 102 | repaired |
| sensor idle, off by default, unavailable or unknown | not heating | same |
| sensor renamed, suffix kept or not | not heating | same: still wrong while the tank heats (N4) |
| another brand's sensor, or a second optimizer's | not heating | same, not confused |
| pump names space heating or idle, pump stopped, or supply colder than the tank, flag on | the pump's word wins | same |

The flag is false when the optimizer is off (`_fixed_mode_action` never sets it). An unavailable sensor that kept its attribute would be drawn as heating, but Home Assistant drops these attributes when an entity is unavailable.

The flag is what the plan runs now, not a measurement. A pump that heats the house against the plan, with no duty reading and no supply probe, is now drawn as heating the tank. That is what the sensor itself says, so I do not count it as a fault of this change.

## 4. `unique_id`

**Confirmed.** In Home Assistant 2026.12.4, `helpers/entity.py` has `unique_id` as a property and never as a state attribute; `write_unavailable_state` in `helpers/entity_registry.py` does not write it either. Driven on the head card: `switch.heat_pump_optimizer_away` is found, the same switch renamed to `switch.holiday` is not, and with an invented `unique_id` attribute it is.

**Owning seam: `PlanSource._awayEntity`** in the card. The repair exists beside it: `deviceTwin(plan, domain, translationKey)` finds a renamed boost switch through `hass.entities`, which I also drove.

## 5. Controls

| check | result |
|---|---|
| `features_surface.py`, head and merged with main `0d0f03a973` | 1479 checks pass on both |
| `card.mjs`, head and merged | all pass |
| `card_drift.mjs`, head and merged | 20 states moved and claimed, 30 identical |
| `card_browser.mjs`, head | all pass |
| `entities.py`, merged | 3533 pass |
| `structure.py`, head and merged; `comment_ratchet.py`, merged | pass; no budget file changed |
| closure of `features_surface.py`, recorded again | covers every file the run touched |
| `env_drift.py --claims-only` | ok |
| the finder's `n_step_grid.py`, base and head | `seams_total=0` on both |
| mutation proof: main's card under the new tests | `features_surface.py` names 18138, 20763 and 23776; `card.mjs` fails one check, the tank-heating one |
| `VERSION`, manifest version, release notes | untouched |
| main now at `5009cc8a38` | merges cleanly; its 4 new commits touch no file of this branch |

`n_step_grid.py` is flat by design here, since the step did not change.

## Notes

- N1. Note: claim: the body says the test fails on "each one that differs or that it cannot place". Section 1 shows forms that pass. Say in the body: fallbacks written as a ternary (other than `=== null ?`), as 0 or through a new helper are not compared, and 66 names are compared with all entities together.
  Carry: dismissed: body wording, corrected when the pull request is opened
- N2. Note: harness: let `_cp_planted` say "plant text not found" instead of naming the plant.
  Carry: dismissed: optional message improvement, no wrong value hidden
- N3. Note: harness: a slider without `max` or `step` ends the script with a `TypeError`, so later checks do not run. Still red.
  Carry: dismissed: still red, only the message is poor
- N4. Note: the process view does not find a renamed hot water sensor. `deviceTwin` would. The body names only the home without a tank thermometer.
  Carry: R12-SIMPLIFY-P17
- N5. Note: the main card does not redraw when only this flag changes; its signature leaves the sensor out. The process card does redraw. The plan sensors normally change in the same update, so the delay should be short. I did not measure it in a real Home Assistant.
  Carry: R12-SIMPLIFY-P17
- N6. Note: `_awayEntity` reads `unique_id` (section 4). No group owns it by name; R13-CARD-HOUSE is the nearest card group I found, and the orchestrator should confirm it.
  Carry: R13-CARD-HOUSE
- N7. Note: per-entity comparison of the 66 names, with the `|` case first (section 1).
  Carry: dismissed: no wrong read exists today and the work is moderate

## Commands

`PYTHONPATH=tests:tests/hastub` for each Python script; `plan_view.py` before the card scripts.

- `python3 tests/features_surface.py`, `node tests/card.mjs`, `node tests/card_browser.mjs`
- `node tests/card_drift.mjs 1af297f6c8` (head), `node tests/card_drift.mjs 0d0f03a973` (merged)
- `python3 tests/entities.py`, `python3 tests/structure.py`, `python3 tests/comment_ratchet.py`
- `tests/derive_closures.sh --single tests/features_surface.py --record-only --out-dir <dir>`, then `python3 tests/closure.py check --in-dir <dir> --partial`
- `python3 tests/env_drift.py --claims-only 1af297f6c8`
- `python3 tools/audit/classes/n_step_grid.py --tree <base or head>`

The plants, the replay and the two drives are my own scripts, not the finder's. They load the new block out of `tests/features_surface.py`, or both cards through `tests/card_rig.mjs`. They are not committed.

## Not run

- `tests/run.sh` as a whole, the mutation table and `prepr.sh`; the scoped gate's result is the builder's.
- `env_drift.py --all`: no solver code changed; only the claims form ran.
- The body lint and the red history: there is no pull request.
- `archscore`: the builder's dS 0 is not re-derived.
- Screenshots by eye: the only drawn change of the slider is its maximum.
- A test run on main `5009cc8a38`; the merged runs are on `0d0f03a973`.
