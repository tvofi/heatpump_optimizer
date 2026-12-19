Roster group R11-OWNER-ROLE-SLOT-PICKERS-P2, cut from origin/main. It answers the two carries R11-OWNER-ROLE-SLOT-PICKERS (#4347) left open. No production code changes: Part 1 measures that nothing reads a mixing-valve position, so no key is built. Part 2 measures that every surface agrees with the scenario price input's unpublished placement. That measurement now lands as a check in `tests/entities.py`, so a later seat can re-run it.

Carry 0: answered by measurement, no key added (item 7e3d8ff8). Nothing reads a mixing-valve position at the merge base, so a position option key would be dead configuration. Commands are under `## Figures` (Part 1). The valve readers that do exist take a °C value or write a set-point. `smart_read` reads `CONF_MIXING_VALVE_TARGET_ENTITY` (an indoor °C target). `smart_write` writes `CONF_MIXING_VALVE_WRITE_ENTITY`, and `CONF_VALVE_OUTLET_TEMP_ENTITY` is a temperature. No `_SLOTS` row in `topology.py` is a valve position, and the card reads no valve position either. If a key is added later without a slot or an unpublished reason, the existing census `every optional entity role is a setup slot or deliberately unpublished` (`tests/entities.py`) turns red.

Carry 1: verified, check built (item c46a65ad). `CONF_SCENARIO_ENTITY` stays unpublished as `_TARIFF`. The setup-topology view, the options flow, the config flow and the card all agree with that placement:
- **Setup topology view.** `describe_setup` draws only `_SLOTS` rows, and the scenario input is not one of them (the existing census pins this). The new check goes further: assigning the scenario input leaves `describe_setup`'s whole output unchanged in each of the 32 setups.
- **Options flow and config flow.** The input is offered only on the `scenario_savings` page. That holds for its `_OPTION_FIELDS` row and for both flows' `strings.json` step data. The repair flow `issues/scenario_external_offer` also offers it, and that flow belongs to the scenario-savings option too.
- **Card.** The card names the input only as the health label `health.input_scenario_entity`, which is the input-health list, not the plant layout.

No surface disagrees, so the only change is the pin.

D12 matrix (Part 2 check; Part 1 builds nothing to vary): every combination of source (single, hybrid), wood heater (off; on with its tank probe), zones (one, two: two tanks need two zones with a throttling valve and the probe), and mixing valve (`none`, plus each of the three throttling modes `manual`, `smart_read`, `smart_write`). That is 2×2×2×4 = 32 setups. In each setup, assigning the scenario input must leave the output unchanged. The null control for each setup is the buffer probe `CONF_BUFFER_TANK_TEMP_ENTITY`: assigning it must change the output, which proves the comparison can see a slot. A precondition check asserts the matrix reaches the `no_valve`, `single_tank_valve` and `two_tank_4way` layouts. Goldens are untouched because the diff is test-only.

## Head

817cc9d6464c1376792cee37fb127c3c345dafcf, measured 2026-12-19T12:32Z on origin/main 82fd691f54742ebb498b9e79363e1ec14a6a2eda (the merge base).

## Mutation proof

The diff changes no production line, so `vacuous_probe.py` draws no mutant: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)`. Instead, the new checks are shown to detect by breaking production by hand. Each breakage ran in a copy of the head tree, and the command was `PYTHONPATH=tests/hastub python3 tests/entities.py`. The reds below are those that did not fail on the unmodified head.

- **P1: picker moved off its page.** `config_flow.py`, in the `_OPTION_FIELDS` row `_F("scenario_savings", CONF_SCENARIO_ENTITY, ...)`, the step was changed to `"grid_fees"`. It turns `the scenario price input is offered on the scenario-savings page only` red, with `[['config/scenario_savings', 'options/scenario_savings', 'picker/grid_fees']]`. The 14 per-language label/description checks also go red, but only because the strings were not moved. If the strings moved with the picker, the new check would be the only red.
- **P2: layout reads the price input.** `topology.describe_setup`'s setup dict was given `"price_in": config.get("scenario_entity")`. It turns `the scenario price input draws nothing over all 32 setups` red, with `False/False/off/none: the scenario price input moved the layout; ...`. The existing census `every optional entity role is a setup slot or deliberately unpublished` stays green under P2, so this route is covered only by the new check.

Both copies also show the same five reds that come from the copy itself: it is not a git repository (the baseline-worktree and handover `updated-for:` checks fail), and one `hb:positive_control` timing check failed. All five fail in P1 and P2 alike, and neither breakage touches what they read.

## Null control

On the unmodified tree, all four new checks are `ok` (`PYTHONPATH=tests/hastub python3 tests/entities.py` at the head). Each check carries its own null control:
- **The page rule tells pages apart.** `_steps_offering(CONF_BUFFER_TANK_TEMP_ENTITY)` is non-empty and does not include `options/scenario_savings`.
- **The comparison can see a slot.** In every setup, assigning the buffer probe changes `describe_setup`'s output.
- **The matrix reaches every layout.** The three layouts named above all appear.

## Figures

- Part 1, readers of a valve position: `git grep -nicE "valve.{0,40}(position|opening|percent|stroke)" -- custom_components/` prints `mixing_valve.py:1`, and that one hit is the comment at the four-mode table (`MODE_NONE`). It covers the card, `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`. Null control: the same pattern with `(target)` matches 278 lines in 25 files (summed by `| awk -F: '{s+=$2;n++} END{print n" files, "s" lines"}'`).
- Part 1, option keys: `python3 -c "import sys;sys.path[:0]=['tests/hastub','custom_components'];from heatpump_optimizer import const;v=[n for n in dir(const) if n.startswith('CONF_') and 'VALVE' in n];print(v,[n for n in v if any(w in n for w in ('POSITION','OPENING','PERCENT','STROKE'))])"` prints six valve keys (`CONF_MIXING_VALVE_MODE`, `_TARGET`, `_TARGET_ENTITY`, `_WRITE_ENTITY`, `_WRITE_TARGET_KIND`, `CONF_VALVE_OUTLET_TEMP_ENTITY`) and `[]` position-named. The six-key list is the rule's own null control: it shows the filter runs over real names.
- Part 2, setups: 32 is the size of `_scen_cells` in `tests/entities.py` (2 sources × 2 wood × 2 zones × 4 valve modes from `mixing_valve.SELECTABLE_MODES`). The check prints the size in its own name.
- Scoped gate: `python3 tests/closure.py select --diff 82fd691f54742ebb498b9e79363e1ec14a6a2eda --workdir "$D"` prints `MODE: SCOPED -- 3 script(s) run, 40 scoped out` (doc_claims.py, entities.py, harness_headers.py). At the head: `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` printed `ALL 475 checks PASSED`, and `PYTHONPATH=tests/hastub python3 tests/harness_headers.py` printed `ALL 112 HARNESS HEADER CHECKS PASSED`. The first commit's comment had one sentence over 40 words, which the doc_claims comment ratchet refused locally. The second commit split it.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at the head printed `ALL 3232 ENTITY CHECKS PASSED`, exit 0.
- Structure: `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`.

## Architecture score

n/a: test-only diff; no production module changed.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
