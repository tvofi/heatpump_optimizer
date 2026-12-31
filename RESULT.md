# r13-card-python-test: the card compared with the Python code

Commit `b5e500ff45aba882c2a448da6e68a95e387a5326` on `refs/heads/handoff-wip/r13-card-python-test`, one commit on main `1af297f6c8`.

The test is built and the card agrees with it. Two faults in the card are repaired. **One item of the brief was not done as written: the quiet-mode step stays at 0.01.** It needs a decision, below.

## Decision needed: the quiet-mode step

The brief asks for 0.01 to become 0.05. It was 0.05 until 28 December, when `528b11f3c8` changed it to 0.01 on purpose (#3783). The study did not mention that. Setting it back brings the old fault back:

| card | `n_step_grid.py`, `seams_card` |
|---|---|
| step 0.01 (main and this branch) | 0 |
| step 0.05 | 1: `range sanitises stored 0.62 to 0.6` |

`tests/card.mjs` also pins 0.62 on this slider's grid, so 0.05 fails there. The comfort and hot-water sliders were made finer than the settings page (0.1 against 0.5 and 1) in the same commit, for the same reason.

What the test does instead: a step that skips a value the program offers fails. A finer step must be declared in `_CP_FINER`, and an entry that is no longer finer fails.

If 0.05 is still wanted: apply `quiet-step-0.05.patch`, take `wi-quiet-frac` out of `_CP_FINER`, change the "a coarse step" plant, and drop 0.62 from the `card.mjs` check.

**So the "red on main for the step" the brief asks for does not exist.** Main's step is accepted; the red for a wrong step is a planted 0.1.

## Disagreements found

| card on main | what is wrong | what became of it |
|---|---|---|
| `:18138` comfort slider, max 24 | settings page and both service forms have 26 | repaired: 26. No published attribute carries this limit, so it is a literal the test holds |
| `:16414` "try a degree", held to 16..24 | same limit, second copy | repaired: 26 |
| `:20763`, `:23776` read `dhw_heating_active` off the plan sensor | the plan sensor never publishes it, so the process view always read "not heating the tank" from it. Not in the study | repaired: read from the hot water temperature sensor, which publishes it |
| `:11163` reads `unique_id` | Home Assistant puts no unique id in a state's attributes, so a renamed away entity is not found this way. Not in the study | declared, not repaired; no owner group named yet |
| `:6222` `zones`, `:6250` `zone_forecast` | published by nobody | declared, owner R13-NZONE-FULL-MODEL |
| `:18425` quiet step 0.01 | deliberate | kept, see above |

**The `dhw_heating_active` repair is partial.** The hot water temperature sensor is off by default without a tank thermometer. Such a home still sees "not heating the tank" unless its pump reports its own duty. Closing that needs the plan sensor to publish the flag, which is more than the card, so it was not made.

Three test fixtures supplied that flag on the plan sensor, which hid the fault. They now supply it on the sensor that publishes it.

## What the test compares

In `tests/features_surface.py`, after the service-form comparison. It lists everything from the card's source with the repository's own tokenizer.

1. **Fields:** all 5 sliders and number fields (`wi-temp`, `wi-dhw-min`, `wi-quiet-frac`, `sp-setpoint`, `wi-wood-liters`): min, max and step against the settings page and every service form with that setting. Wood litres have no such field; the program's own slot check judges them. Clamps on a what-if draft value are compared with the slider.
2. **Fallbacks:** the 11 values typed for an absent attribute, against the program's defaults: comfort 21, day hours 7 and 22, hot-water minimum 45 (two places), its ceiling 45, manual window 20 (two places), quiet share 1, `SEK`, and `°C`.
3. **Names:** 93 names at 155 reads, followed through variables, functions, callbacks and computed keys. Names read through `attr`/`attrRaw` are compared with the plan sensor alone; the rest with all entities together, so a name read off the wrong one of those is not caught.

An unknown field, an unreadable limit, a computed name or an attribute object it cannot follow fails with the card's line. Six names Home Assistant writes itself are listed in `_CP_HA`.

**Outside it:** time fields, sub-fields inside an attribute, and other typed constants (0.05 kW "running", boost lengths).

## Red, green and controls

- Main's card, new test: `card:18138 wi-temp max is 24, the program's comfort_temp_day has 26`, and `card:20763` and `card:23776 reads dhw_heating_active, which the plan sensor does not publish`.
- Main's card, new `card.mjs` check (tank being heated): 1 check fails, that one. On the branch all pass.
- Null control: `max="26.0"` for `26` passes.
- Planted, each reported with its line: wrong limit, coarse step, undeclared step, unknown field, wrong clamp, wrong typed fallback, wrong named fallback, unknown name on the plan sensor and on another entity, uncomputable name. A declared name that becomes published fails too.

## Commands and output

| command | result |
|---|---|
| `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=1af297f6c8 ./tests/run.sh` | rc 0: 15 scripts passed, 31 scoped out; among them `card.mjs`, `card_drift.mjs`, `features.py`, `features_surface.py` (1479 checks), `entities.py`, `doc_claims.py`, `class_ratchet.py` |
| `node tests/card_browser.mjs` | all browser checks passed |
| `python3 tests/structure.py` | rc 0, no budget raised |
| `python3 tests/comment_ratchet.py` | OK, 1844 long units at base and head |
| `tests/derive_closures.sh --single tests/features_surface.py` | 4 files added: the card and 3 of `tools/audit/archscore/metrics` |
| `tools/audit/archscore/score.py --delta` | dS 0, NULL |
| `n_step_grid.py` | `seams_total=0` |

`card_drift.mjs`: 20 states moved and are claimed, 30 identical. In all 20 the only change is `max="24"` to `max="26"`.

During the gate the card file held the 0.05 step for about 11 seconds. Only `features.py` was running that could have read it, and no Python test names that step.

## Not run

- `prepr.sh`, the body lint and the red-history check: no pull request was opened.
- The 31 scripts the scoped gate left out.
- A gate on newer main. Main moved 16 commits during the run (now `0d0f03a973`); `git merge-tree` merges without conflict, and none of those commits touches a file of this branch.
- The comms topic `build` still held another job's snapshot (the policy wording); it was not used.
