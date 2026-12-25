**The card draws a house of zone groups group by group.** R12-NZONE-CARD-DOCS, stage A. The temperature chart gets one named line per group, the setup drawing one box and pipe per group, the process view each group's name and reading, and the Health page one learner row per group, in all six card languages. A house without groups looks as it did.

Stacked on `d552bf0de7c7`'s line: the card batch `465dacbe4cae` with R12-MOVE-M5-CARD-SPLIT parts 2, 3 and 4 merged in. No landed code of the cycle surface is needed: absent attributes draw as today.

One owner, `withZoneGroups`, joins the groups the setup layout names to their published rows by id, never by place in a list. The layout's plant lists its zones in the order they are piped, which is another order when some groups go around the valve.

Release note: none until part 3 of the cycle surface and the setup form have landed. No form stores groups yet. The What-if sliders are the one visible change today: they show a stored value as stored.

## Head

`c530e75d38cab4a3b7cd340d8b4005b6c9069296`. This group alone: `git diff` against the merge of `a979a641fa56` (the batch with parts 2 and 3) and `d552bf0de7` (part 4).

## Decisions a reviewer should see

- **The house keeps a box of its own**, with no pipe to it. The house's own inputs, such as the indoor thermometer and the flow meter, have no group to belong to.
- **No pipe is drawn to a zone whose row says nothing heats it.** The layout editor still draws it, or an edited layout would not match.
- **The process view shares the pump's flow evenly** over the heated groups the pump reaches, marked assumed. The older 40/60 share describes two floors. How flow really parts over groups is not published.
- **A series that is not one value per forecast row is not drawn.** Its times would be a guess.
- **A tooltip lists eight zones and counts the rest.** With 32 it ran past the dialog's foot.
- **A long zone name is cut to its box**; the box's own name keeps it whole.
- **#3783:** the What-if sliders' steps are 0.1 degrees and 0.01. The temperature sliders went from 0.5, the quiet share from 0.05.

Limits, not solved here: the process view of a house with very many groups (seen at 32) is drawn whole but too small to read. A chart panned into the past has no recorded line per group, because no recorded entity per group exists yet.

## New places that build markup

None builds a new element of its own. `zoneFacts` gives text lines to the setup box, `healthZoneRow` calls `healthModelRow`, `tooltipRows` adds one row to `tooltipHtml`'s list, and `setupSvgHtml` calls its own `box` once per group. Zone names are escaped where those four write them.

## Duty 1: the fixture is bound to the producer

`tests/zone_rows.py` holds the fixture and the comparison. `tests/features_surface.py` compares it with `ZoneView`, `ZonesView` and `PlanHorizon.zone_temps` in `payload.py` and with what the plan sensor really shows for a horizon that carries `zone_temps`. Nothing is declared today and the check passes. What the sensor shows is compared too: `zones` is a list whose rows have exactly the fixture's keys and types, and `zone_forecast`'s keys are the rows' `group_id`s, in their order. Each step of a series is a number or None. Twenty-four planted differences are each a fault, among them a series keyed by label or by place, a series whose steps are `{"t", "v"}` rows or words, one with a single word in it, a series that maps its steps, rows that say `id`, rows without a temperature, and rows without a series. The design's own shape is none, and neither is a whole number of degrees or a step without a value. The setups in the fixture are the real `describe_setup`'s. A second check reads every hold and verdict code out of `zone_learning.py` and `room_history.py` and requires words for exactly those.

Two assumptions part 3 has to keep, or the check turns red: `zone_forecast` is a mapping from group id to one value per `forecast` row, and a row's keys are the design prototype's (`group_id`, `label`, `temperature`, `measured`, `heated`, `target_c`, `min_c`, `emitter_kind`, `verdict`, `call_share`).

## Duty 2: sentences left for part 3 to write

None of these is in the tree. The card pictures are not taken again, because the sample house has no groups and its pages are unchanged.

- `README.md`, the model paragraph: "with two zones when you have them, or as many zone groups as you define".
- `docs/dashboard-card.md`, the chart: "A house of zone groups draws one dashed line per group, under the group's own name; one that no thermometer reads is marked (modelled). The hover lists eight and counts the rest."
- `docs/dashboard-card.md`, the setup page: "A house of zone groups has one card per group beside the house's own: its temperature and whether it is measured, its target and lowest temperature, and a line where nothing heats it."
- `docs/dashboard-card.md`, the process view: "Each zone group is a room of its own in the house. The flow is shared evenly over the heated ones and marked assumed."
- `docs/dashboard-card.md`, Health: "One row per zone group: how far its own heat loss is learned or why it is held, whether its heating can be told apart from the others', and how much of the time its rooms call for heat."
- `docs/how-it-works.md`, the learner table: a row for a zone group's loss ratio, learned from its own thermometer and held where its heating cannot be told apart.
- `docs/configuration.md` (two-zone model) and `docs/setup.md` (the five house questions): that a house can be split into zone groups instead of two floors. These wait for R12-NZONE-CONFIG-FLOW's form as well.

`ROADMAP.md` says what is missing and names stage A (round 12) and stage B (round 13). `docs/architecture.md` names the new owner and the fixture.

## Mutation proof

The new block of `tests/card.mjs` on the base's card fails at its first check, the chart's named traces, and stops there. On this card, 36 hand-made wrong versions of the added lines, one at a time, are all refused. Nine survived an earlier version of the checks and got checks of their own; the ninth, rows joined by their place in the list, was found by the review of `82b033b48a`. One of the nine was a fault: a zone held for its own missing report was called "another zone".

The steps of a series, found by the review of `c621c322a8`: with `tests/zone_rows.py` as it was there, the red case of `tests/features_surface.py` fails and names the steps as rows and as words as passed. At this head it passes. Seven wrong versions of the changed condition, one at a time, each fail the section: no check of the values, any value instead of all, `and` for `or`, words allowed, None refused, no length check, and no check that a series is a list. The last is the mutant that review found alive.

`tests/card.mjs`, the money line of the What-if answer: its tags are now stripped until none is left, which CodeQL asked for (`js/incomplete-multi-character-sanitization`, on #4920). With the strip removed, "every sign pairing of the two pricings reads its own side" fails.

## Null control

- `node tests/card_drift.mjs` against the base, before the slider commit: identical in all 50 states. At this head 20 states move and are claimed, by the three sliders' `step` attribute alone.
- Every install of `tests/plant_cells.py`, 992 of them, each with every assigned sensor live and silent: the setup page, the Health page and the process card, the base's card against this one: 1984 cells, 0 different, none thrown. A planted change of one class name is seen in every cell tried.
- The browser suite's picture check (P40) finds every committed picture still the page this card draws.

## Combination matrix (D12)

No Python file under `custom_components/` changes, so hours under the minimum, overshoot, cost with the store's end heat priced, starts and hot water are the base's in every row. The independent plant was not run: it would run the same code twice.

| Install | Without groups | With groups, tested in `tests/card.mjs` |
|---|---|---|
| One zone, two floors | identical, the 992 installs above | 1, 2, 3, 5 and 32 groups |
| No valve; valve before every zone; slab around the valve; two tanks on a 4-way valve | identical | each layout with 1, 2, 3 and 5 groups; two tanks from 2 groups on, the least that layout takes |
| Slab, radiators, no emitter | identical | in turn over the groups; no disc and no pipe for the last |
| Group thermometer reads, or not | does not exist | measured, and "from the model" |
| Two-floor switch still on beside groups | does not exist | the floors' inputs stay in the house's box |
| Hot water | identical | on in every row; the hot-water box and its pipe do not read the zones |
| Combi store, buffer kinds, second heat source, PV, cooling, room heat | identical | stays as today: none of their drawing reads the zones |
| Light and dark, six languages | identical | every string in every language, by the parity check; looked at in light and dark, English, German, Finnish and Swedish |

## Figures

- `python3 tools/audit/archscore/score.py --diff` against the base: dS +0.0000, NULL. No budget is raised.
- `PYTHONPATH=tests/hastub python3 tools/audit/classes/n_step_grid.py`: `seams_card` 3 at the base, 0 here; total 0.
- `node tests/card.mjs`: all checks pass, 27 of them in the new block.
- `node tests/card_browser.mjs`: all checks pass.
- `python3 tests/features_surface.py`: 1148 checks, all pass.
- `python3 tests/mutation_table.py --scope changed`: refuses to run here, on the stale pin the batch carries (Red checks). This group adds and edits no production Python line, so its own unpinned count is 0 before and 0 after; the tree's total, read by `tests/entities.py`, is 1431 at both ends.
- The scoped gate reads `MODE: FULL`, because `tests/closure.py` and `tests/run.sh` list the new fixture as shared plumbing. The closures of the five scripts that read it are recorded in this diff. That recording also needed four process pictures, which `tests/doc_claims.py` reads, excepted from `INERT` like their fourteen siblings. The full run is left to CI.
- The two closure recordings made from runs that exited 1, `tests/doc_claims.py` and `tests/entities.py`, read every file: both were recorded again at `fb03795960` with `tests/derive_closures.sh --record-only`. In both scripts a failed check does not stop the run, and each run printed its closing count: 1 of 488 checks failed, and 2 of 3357, the failures under Red checks. `tests/doc_claims.py` read the 366 files of its committed closure. `tests/entities.py` read 736 of its 738 and none outside it. The two it did not read, `dev/audit/rounds/round5/D11/seat-b/corpus_churn.py` and `tools/pr/figure_registry.json`, only widen the scope. The one later commit changes the text of `tests/card.mjs` alone.

## Text rule (ADR-R12-049)

No sentence of the findings listed in the roster row changes here. D6-s4-01 and D5-s4-18 name the card file; none of their sentences is touched.

## Red checks

Each is the base's and was read there too, or is named in the batch's own body:

- `tests/structure.py`: `module_excess_loc` 19939 against 19930, the same at the base.
- `tests/harness_headers.py`: 3 of 119, the pin of `dev/audit/harnesses/duty_switch_seeded_descent.py` and two printed results of a round 4 harness, the three part 2's body names. `prepr.sh` reads the first as `inline walks`.
- `budget-raise-gate`: the batch raises a cap in `tests/features_frozen_budgets.json`, and it is red until tvofi approves at the head. This group raises none. The body lint refuses this body for the same cap, since the reasons stand in the batch's body. No cheaper detector exists: it waits for a person.
- `prepr.sh`, no version edit: the batch carries main's 11.0.8 stamp. This group touches no version.
- `governance / wave-script`, AGREEMENT UNMERGED, and `prepr.sh`, merged tree: main at `771c3df737` conflicts with the base in the card file alone, and with this head in the same file alone. The base is the one the orchestrator named, so main is not merged here.
- `prepr.sh`, carry: it reads the round 11 roster. `python3 tools/audit/carry_audit.py --roster-ref origin/handoff/audit-r12-roster check` routes 3 of 3.
- `tests/doc_claims.py`: two long comment sentences in `zone_groups.py`, which this group does not touch. It compares with the merge base, and fails in a full clone; the review of `c621c322a8` read it as passing in a shallow one.
- `ledger` and `mutation`: the stale pin on `_multi_start_minimize` in `optimizer.py`, and the unpinned sites of the Python lines below this group.
- `tests/entities.py`: "the unpinned total may only fall", 1431 sites against the recorded 779, the same 1431 at the base. And P10, the fuse advisor's what-if, which the base fails too and R12-MOVE-M5-CARD-SPLIT part 3 names. The freeze check of `tests/features.py` passes.

The cheaper detectors are those scripts. The red history of the commits below was not read here; the pull request's own check reads it.

## Unpinned sites

None of this group: it changes no production Python line.

## Forward-carry

- The sentences under Duty 2 and the two shape assumptions; and part 3's own test should give the shape check rows its real builder made, since the fixture's are put into the payload by hand. `docs/dashboard-card.md` Carry: R12-NZONE-CYCLE-SURFACE
- The process view draws a pipe with no flow to a zone without an emitter, because `layout_edges` lists an edge to every group. `custom_components/heatpump_optimizer/topology.py` Carry: R12-NZONE-CYCLE-SURFACE
- A group box's Configure button names the group, because no options page owns groups yet. `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` Carry: R12-NZONE-CONFIG-FLOW

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
