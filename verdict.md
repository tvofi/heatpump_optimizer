Fix review: merge 81c6c8d967de83b43a0621abf3d408024d26b23d

R12-SEAM-config-validation, review round 2: the delta over 9c9b00685e9b1f83ad085cdbfec05ef31bd56132, which holds the answer to round 1's block and the whole of part 2. No bus-nonce was given in the brief. The body is `handoff-body/r12-fix-config-validation-p2` at f2453364d5; it names this head.

## Round 1's block, by its own cases

Answered. The claim is narrowed to price sources, and a census in `tests/config_flow_steps.py` puts every entity picker of the option registry and the setup fields in one of three sets, or fails.

- `solar_pv` export price: a missing and an unavailable sensor were stored without an error; both are now refused with `price_entity_empty`. So are unknown, nan and inf.
- `scenario_savings` entity: one with no state is refused, in the options and in the wizard.
- Weather entity: not refused, and given a disposition: the forecast's own warning, `weather_forecast_available` and the stale hours report it. Read, not driven again.
- The live grid fee sensor, which round 1 missed, is refused the same way.
- The hybrid source's cost entity is a price too; it is in the monitored set (`const.py:1954`).

My probes on the export price and the grid fee, 10 states each: 5 unreadable refused, 5 readable saved (zero, negative, öre, EUR/MWh, no unit). Clearing an entity in force saves; swapping it for a missing one is refused; a stored price entity unused under Tibber is read when the source changes to it.

## Finders' harnesses, 9c9b00685e -> head

RESULT D17-s2-02 dhw_on_quick_no 0 -> 1; controls dhw_on_quick_yes 1 -> 1, dhw_on_auto_offer 1 -> 1 (`b_dhw_windows.py`, run with only `price_entity_error` stubbed at both ends, because its made-up price entity has no state)
RESULT D17-s1-04 ignored 4 -> 1 of 19 (`quick_setup_e2e.py`); its three tank answers 3 -> 0; the one left is the first note
RESULT D4-s2-04 range_cells_no_bound 28 -> 0; control null_control_no_bound 0 -> 0 (`f3_range_bounds.py`, its probe given a `hass`, which it lacks, at the head)
RESULT D4-s2-04 number_field_codes_without_range 6 -> 6 (`error_keys.py`); it reads the catalogue text and cannot see a placeholder, as the body says
RESULT #4463 untested_accepted 0 -> 0, options_untested_saved 0 -> 0; control readable_accepted 1 -> 1
RESULT quick setup oracles_held 13 -> 13 of 13 (`b_quick_setup.py`, same stub)

D4-s2-02 and D12-s3-05: the body found no finder harness for them, and I did not find one either. They rest on the branch's own tests and the mutants below.

## Mutation proof

24 of 24 targeted mutants killed, each in its own copy: the live price refusal, its two conditions and the grid fee page; the scenario series, its kept entity and its in-use test; the kept price entity; the on/off stand-down, both page refusals, the hand-back call, its fault hold and its scope; the tank answers, their comparison and their store past the default rule; the hot water switch; the empty pre-fill and its offer switch; a cleared value's default; the named field, its declared range, and the brief's named setting.
Null: an inert edit leaves both control runs green.
The flow mutants ran against 8 sections of `tests/config_flow_steps.py` (127 checks), the others against the whole of `tests/features_actuation.py` or `tests/assistant.py`. A first run of mine was discarded: its copies lacked a file the script reads, so it failed without a mutant. The body's drawn table was not re-run.

## Actuator (contract step 16)

The on/off stand-down skips a frequency write. It ends when the compressor is declared modulating or its on/off declaration, the older `clamp_planned_levels` included, is removed. The frequency an earlier release wrote is handed back by the first cycle with nobody asked, and a latched fault holds that write until it clears; checks drive each. A pair completed by a path other than the two pages is not refused, but it only observes.

## Merge, ratchets, claims

- Merges cleanly with main at 744e9a7735 (`git merge-tree` exits 0). Under `custom_components/`, main's newer commits touch only the manifest and the card file.
- `structure.py` passes at the head; the four metrics that move all go down.
- Architecture score, re-run: dS +0.0012 IMPROVES, coord_footprint 2509 -> 2507.
- `env_drift.py --all 29be5a78`: no unclaimed drift over 57 scenarios, no stale fixture. `VERSION`, manifest, notes and goldens untouched. `card_drift.mjs` was not run; the card is untouched.
- Green at the head: `config_flow_steps` (1169 checks), `features_actuation`, `features_surface`, `assistant`, `guard_pins`, `debug_collect`, `ha_contract`, `doc_claims`, `structure`, and `entities` (3291 checks, on a second run alone; the first was cut at my own 1500 s cap while other suites ran).
- Not run here: `stress.py`, which the body reports red on 1 of 136 checks, a cost bound recorded on another machine, at 328eb0f7d3.

## Notes

Note: undisclosed-residue: on Configure > Quick setup, clearing a wood tank probe while the tank answer stays yes is still ignored: the old probe stays stored and is suggested again. The body gives "ignored 4 -> 1" and adds that the harness's own perturbation also reads 1, but the two are different cases: the perturbation leaves the wood tank's change to no, this head leaves the cleared probe. The finding text of D17-s1-04 counts three tank answers and all three are fixed, and this behaviour is older than the branch, so it does not block. The seam is `async_step_quick_setup`, whose baseline puts the stored probes back into the answers.
Carry: R12-SEAM-config-validation

Note: tank-edge: answering no to a wood tank and picking a new probe in the same submit clears the volume and stores the probe, so the page reads yes again next time.
Carry: R12-SEAM-config-validation

Note: plan-items: D10-s1-03 is unbuilt, as the body says, because the finding texts hold no section for it; the plan still lists it.
Carry: R12-SEAM-config-validation
