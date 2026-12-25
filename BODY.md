Ten reviewed changes of round 12: what the integration writes to the pump and gives back, what it counts as a reading, and what the setup and options pages save. The first part of batch D. The part that changes how the solver plans a combi store or several zones follows in a pull request of its own.

Closes #4416
Closes #4417
Closes #4422
Closes #4424
Closes #4435
Closes #4440
Closes #4442
Closes #4447
Closes #4448
Closes #4449
Closes #4464
Closes #4485
Closes #4748
Closes #4765

## What a user sees change

- An unload, a removal or Off gives the pump's night-mode switch back, and a circulation pump is no longer switched on because its earlier state was unknown.
- A supply that the plan switches off at a quarter's start is switched off in that quarter.
- A repair about a disinfection switch or a grid fee goes when its cause has gone.
- A setup or options page saves only the fields it showed.
- An automation that sends a number outside the options page's range to `apply_schedule`, `simulate_plan`, `assign_entity` or `set_thermal_parameters` is refused. Most were accepted before. Stored values are not touched.
- A `silent_mode_power_fraction` under 0.6 is refused, not raised to 0.6.
- The card's what-if sends an end of day of 00:00 as hour 24. It sent 0, which was priced as no comfort day.
- A house with the combi switch on, but a plant that cannot use the store, plans its hot water with a coil's temperature offset (10 K) where it used the store's (5 K). It concerns only a house with a supply sensor or an entered outlet limit of the pump.
- Restarts and saved settings no longer hold Home Assistant up for a moment.

## What it holds

Each item was reviewed at the sha in the second column, and each verdict reads "merge". The findings built, the alternatives, the proofs and the figures are in the item's own body.

| item | reviewed sha | its body | verdict |
|---|---|---|---|
| R12-SEAM-config-flow-input | `ea9f52cb1c7e313eb499221595ceb0de757918df` | `handoff-body/r12-fix-config-flow-input` at `293e8e8d2f0a` | `probe/pre-config-flow-input-ea9f52cb-local` at `c494f0a80d0c` |
| R12-SEAM-inputs-freshness-F | `e586a2f4d44a44230c9330d79f0d7f6b22e9503f` | `handoff-body/r12-fix-inputs-freshness-f` at `fd87387b6c80` | `probe/pre-inputs-freshness-f-e586a2f4-local` at `ea4e628b956b` |
| R12-SEAM-actuation-release-F | `15307de9520035025aa92764b0a1b3a810a91974` | `handoff-body/r12-fix-actuation-release-f` at `9826a348d58f` | `probe/pre-actuation-release-f-15307de9-local` at `3c0fab20175c` |
| R12-SEAM-actuation-lifecycle | `33b5aef4a5f59c4789d22f2b5dbbe62073a31f55` | `handoff-body/r12-fix-actuation-lifecycle` at `4f934e3fbfdc` | `probe/pre-actuation-lifecycle-33b5aef4-local` at `a511d3087582` |
| R12-SEAM-money-tariff-F | `d95f382e9e3de2686eb40631d891ee41332190d3` | `handoff-body/r12-fix-money-tariff-f` at `7a70959efa73` | `probe/pre-money-tariff-f-d95f382e-local` at `99a20974ef58` |
| R12-MOVE-M2-SOLVE-PIPELINE part P5 | `9d94d8cf0c988d6a25c64a500bc85ce805131bed` | `handoff-body/r12-fix-m2-p5` at `2fafbc066249` | `probe/pre-m2-p5-9d94d8cf-local` at `003ce756b252` |
| R12-MOVE-M2-SOLVE-PIPELINE part P4 | `7b2942eddc6beb2a832d5fa7df286f9381cea106` | `handoff-body/r12-fix-m2-p4` at `a4f3856bd04c` | `probe/pre-m2-p4-7b2942ed-local` at `d0acef1ef8d1` |
| R12-MOVE-M3-DUPLICATION | `6f7ec1d16af4f2e2b886cc91462fdfe4459bc0a8` | `handoff-body/r12-fix-m3-duplication` at `ecbcafe11339` | `probe/pre-m3-duplication-6f7ec1d1-local` at `4db3a906a5c5` |
| R12-NZONE-LEARNER part 2 | `f988e0f2ecd8672e66f97a929e92cedbc01649ec` | `handoff-body/r12-fix-nzone-learner-p2` at `66e00af7b887` | `probe/pre-nzone-learner-p2-f988e0f2-local` at `5479a9729ff1` |
| R12-CLASS-CLOSE-PRODUCT part 1 | `b8a0b43762d3bf97e2e85f3be2602d3f5213dbf1` | `handoff-wip/r12-class-close-product-p1-body` at `95f64cce7a1e` | `probe/pre-class-close-product-p1-b8a0b437-local` at `cd86cf20f04f` |

- **R12-SEAM-config-flow-input.** A setup or options page writes only the fields it showed, and shows what is already held. Setup fields follow the order of the options pages. An empty or reversed compressor frequency range is refused. Price fields carry the currency.
- **R12-SEAM-inputs-freshness-F.** The health record also covers the inputs that the solve, the settlement and the frequency map read by themselves. Only a measurement counts as evidence for the silent ceiling, the night window and the external heat hold.
- **R12-SEAM-actuation-release-F.** When the optimizer lets go of the pump, every entity it wrote goes back to its own value, once: the night-mode switch and a circulation pump removed from the settings among them.
- **R12-SEAM-actuation-lifecycle.** A repair or a warning goes when what it reports ends. A record that cannot be read is told once and not every minute.
- **R12-SEAM-money-tariff-F.** The grid company's product writes its fees only when it is chosen, so a later save keeps the user's edits. The code is config-flow-input's; this adds the checks.
- **R12-MOVE-M2-SOLVE-PIPELINE part P5.** The payload holds each planned step once, not four times. Every published attribute keeps its name, rows and rounding.
- **R12-MOVE-M2-SOLVE-PIPELINE part P4.** A write that belongs to a plan step is sent in the step it was cut for. A quarter that began during a slow device call left up to five outputs on the ended step's value, and a supply due off could stay on for one more step.
- **R12-MOVE-M3-DUPLICATION.** One owner each for the peak charge's excess rule, for the combi rule behind the hot-water offset, and for the ranges that the services take. See "What changes for a user".
- **R12-NZONE-LEARNER part 2.** A house with groups learns its heat loss from all groups together, and one ratio for each group but the first.
- **R12-CLASS-CLOSE-PRODUCT part 1.** A what-if made while away keeps the mold guard at the configured target, as the live plan does.

### Resolved by hand

- `tests/config_flow_steps.py`: both sides added a function at the same place; both are kept.
- `tests/features_frozen_budgets.json`: the line cap is the joined script's length, 106159.
- `tests/features_plan.py`: the stand-ins of the first section take the zone learner's new arguments.
- `tests/features_model.py`: the peak charge's checks move to `tests/features_plan.py`, as the freeze check asks.
- With v11.1.1 (#4922) there was no conflict. One structure row is set to its measured value, `inherited_excess_loc` 768.
- With #4920, now on main: a stored hot-water minimum above the slider's limit keeps this batch's rule, only a moved slider changes it. #4920's note for a minimum the user chose stands beside it, in the card, the page and `tests/card.mjs`. `tests/features_surface.py` keeps both new sections. `tests/golden/claimed_drift.txt` holds this batch's claims alone, on the seven fixtures it moves.

### Added beside the merges

- **The device's name fields.** `device_info` unpacked a `DeviceInfo`. Home Assistant 2026.12 searches the call stack at every unpacking, once for each entity, and 2027.12 ends it. The fields are now plain. On Home Assistant 2026.12.0, 200 calls took 304 ms before and 0.4 ms after, with 2 to 3 deprecated uses a call before and none after. Every field is the same for a chosen, a default and an empty title. No other class that the integration unpacks or indexes is deprecated so.
- **A fit that is not finite gives none.** Readings too far apart to square, or one that is no number, made the joint heat-loss fit return a figure that is no number. `fabric_learning.py` now returns no fit.
- **Checks** for this batch's guards and limits, as sections "Batch D: …" that stand first in the feature script of their subject. The mutation ledger lost the 16 rows whose line this batch rewrote, and has a row for every line it adds or edits.
- **The charge offsets** are set where the parameters are built (`ThermalParameters.from_config`), not assigned afterwards. The architecture score refuses the assignment. 192 configurations give the same fields before and after.
- **Owners for the surviving mutants** (`tests/mutation_survivors.json`). 29 rows get the group that carries them, 27 `R12-LEDGERED-SURVIVORS` and 2 `R12-NZONE-CYCLE-SURFACE`; 31 rows go, whose line is gone or pinned.
- **One closure.** The new checks of `tests/features_surface.py` also read `services.yaml` and the climate stub; `tests/closures.json` lists both.
- **The quality scale's device rule** (`dev/audit/rounds/round4/D10/qs_rules.py`) searched for the text `DeviceInfo(`, which the new `device_info` no longer holds. It now looks for the call, by the class's name or a local one. With the build removed it says todo.
- **One audit seat's files.** The new checks bring D5 seat s8 to 4523 text units over its cap of 4500. `tests/finite_boundary.py` (226) goes to s6: s8 holds 4297, s6 4327. No cap moves.

### Not built here

- D1-s3-06 and D1-s3-74 of R12-SEAM-money-tariff-F have no published text and stay open.
- #3774 stays open.
- The solver part of batch D, with the zone groups' plan, their part in the cycle and the tank's price.

## Head

32ae616ba0b6417f140332b352d3b14cf1afbd12

## Mutation proof

Each item's proof is in its own body, taken at the reviewed sha. For what the join adds:

- Without the finite guard, two tables in the first section of `tests/features_surface.py` fail by name.
- With `device_naming` returning a `DeviceInfo` again, the device's table in the same script fails: its stand-in cannot be unpacked.

## Null control

Each item's null control is in its own body. For the joined tree: the solves and houses that equal main, under Figures, and a full list of steps, a finite fit and a named title beside each new check that refuses a broken one.

## Figures

- **No plan moves.** At 4b13bf22, which has this head's program apart from the offsets' line above and docstrings, 484 solves without an error (52 rows without a combi plan, 51 with one and 18 without an outlet limit, at four tariffs each) equal main 88b4b398 in every published figure, and so do 12 of 12 cold houses over the rolling day.
- **Suites** at 66f87cfe or 7147637d: `features.py`, the seam scripts `_plan`, `_surface`, `_actuation`, `_cycle`, `_dhw`, `_inputs` and `_model` pass whole. `config_flow_steps`, `golden`, `class_ratchet`, `doc_claims`, `guard_pins` and `typing_ruler` pass at c2353cc2, `entities` at 66f87cfe. The tree joined with #4920 (dbbb65dd) passes `card.mjs`, `features_surface`, `config_flow_steps`, `golden`, `plan_view`, `doc_claims`, `class_ratchet` and the claims check. At d0608f6a, four commits before this head, `card_browser.mjs`, `card.mjs`, `frontend`, `layout`, `ha_contract` and eight more pass, and so do `structure` and mypy. After that come only records and the stamp of v11.1.0.
- **With v11.1.1 merged in, at this head:** `features.py` whole (6488), `features_model` (677), `features_dhw` (81), `class_ratchet`, `cycle_lane`, `typing_ruler`, the comment ratchet, the features freeze and mypy pass. `stress`, `optimality` and `edge` are carried: optimality and edge rc 0 at d0608f6a, stress at 2a8916ad with its report check green and 0 of 54 plans changed, and all three with v11.1.1's solver file alone at c298fec7, where stress reads the three winter scenarios red. Since 2a8916ad the only solver change is one line that acts where every descended arm failed.
- **Structure.** Three rows move to the measured value, all under main's: class_excess_loc 15597, module_excess_loc 20070, inherited_excess_loc 768.
- **Fixtures** at c2353cc2: `env_drift.py --all` against main finds no unclaimed drift and no stale fixture. The six coordinator captures move by `schedule`, `dhw_schedule` and `horizon`, `config_flow` by its pages. No solver fixture moves.
- **Mutation table:** 471 unpinned places at this head, main has 474. Each of the 260 places this batch adds or edits has a measured kill; none survived.

## Architecture score

Architecture score: dS +4.0807

`tools/audit/archscore/score.py --diff`, v11.1.1 at 95d25817 to 32ae616b. One copied rule fewer (4 to 3), and private use across modules falls from 6 places to 2. One count rises:

- coord_footprint 2455 -> 2482, +27. The zone learner adds 31: `_space_interval`, `_reanchor_heat_loss`, `zone_learning.replay_model` and `watch_of` are new functions, the second one moved out of the coordinator class, and four beside them carry an interval for every group where they carried one lower floor. The coordinator's own statements fall by 4. `pump_arbiter.py` comes out even: writing back an entity's own value has one owner there now, `_return_own`.

## Red checks

The nightly script on Home Assistant 2026.12.3 is green at c2353cc2, 67 of 67. On 2025.6.0, at 66f87cfe, `hb:positive_control` and the exit status it causes are red: the box does not let the sampler attach to a process. The other 65 checks there are green.

In a pre-push run at c2353cc2 `closure.py check` found the closure of `tests/features_surface.py` two files short. It is recorded again here, and the check is rc 0 over the same run's recordings.

`tests/stress.py` at d0608f6a, two checks:

- `its report costs less than one reference solve`: 53.8 ms against 50.5. This batch's own: the room report asked numpy once for each step and room. Repaired at this head; the report takes 16.0 ms of processor time where it took 29.9. The detector is that check; no cheaper one exists.
- `no scenario exceeds its own recorded cost by the budget factor`: `winter/tariff+cycle`, `winter/tariff+pv+cycle` and `light_new/winter`. Not this batch's: v11.1.1's solver file alone, at c298fec7, reads the same three red, and nothing else. No solve differs from main here.

`tests/harness_headers.py` at d0608f6a read the quality scale's device rule red; repaired at this head, as above.

`tests / replay`, `cycle_cost`: main's since v11.1.1 (#4922), in both recorded houses, and named there with its owner, R12-CLASS-CLOSE-PRODUCT. This batch has not been measured for it.

`tests/features_plan.py`, on one Mac only: "the solved plan charges the tank and the combi store up to the outlet and no further" needs its control above 55.5 and reads 55.27. It reads the same on that machine at v11.1.1 without this batch. In the cloud v11.1.1 is green there.

## Forward-carry

- The payload's rows: a check that reads the rows of the hot-water sensor's `dhw_schedule`, and a plan with a series cut short, which publishes rows where it published none; no code path makes such a plan today. Carry: dismissed: routed on the round 12 roster to R12-NZONE-CYCLE-SURFACE (handoff/audit-r12-roster at f925fb077343), a roster that is not on main yet
- `reanchor_zone_losses` drops the measured loss of a zone whose configured loss is set to 0. Losses (0.1; 0.1, 0.1) then (0.2; 0.0, 0.1) kW/K, all learned at 1: the house reads 0.20 where 0.30 was measured, until the learner recovers. Both are the first failing test. The repair: such a zone holds no kW and has no confidence before the level is solved. Carry: dismissed: routed on the round 12 roster to R12-NZONE-LEARNER (handoff/audit-r12-roster at f925fb077343), a roster that is not on main yet
- `early_cutoff.py`, `threshold()`: a plan that names no room temperature for the step stops it with a TypeError. The solver makes no such plan, and main has the same line. Carry: dismissed: routed on the round 12 roster to r12-solver-starts, batch E (handoff/audit-r12-roster at f925fb077343), a roster that is not on main yet
- `device_info` in `coordinator.py` builds its answer through a local second name for `DeviceInfo`; one name is enough. Carry: dismissed: routed on the round 12 roster to R12-CLASS-CLOSE-PRODUCT (handoff/audit-r12-roster at f925fb077343), a roster that is not on main yet
- A row for each group in the learner's list, with a sentence for each reason and never the code. Carry: dismissed: routed on the round 12 roster to R12-NZONE-CARD-DOCS (handoff/audit-r12-roster at f925fb077343), a roster that is not on main yet

## Friction

none

## Approval

Pending the approving review of `@tvofi` (`owner_gate`) for the code-owned files in the diff. No approval is claimed here.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
