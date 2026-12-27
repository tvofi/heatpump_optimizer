**The card draws a house of zone groups group by group.** R12-NZONE-CARD-DOCS, stage A. The temperature chart gets one named line per group, the setup drawing one box and pipe per group, the process view each group's name and reading, and the Health page one learner row per group, in all six card languages. A house without groups looks as it did.

Rebased cleanly onto `b4890a49ea` (v11.3.2 stamp and #4959). M5 parts 2–4 and the `tests/card.mjs:1189` CodeQL fix (`c530e75d38`) are already on `main`. `6bf1fbbee7` (#3783, What-if slider steps) is omitted here so `tests/golden/card_claimed_drift.txt` stays untouched across the v11.3.2 stamp and is recorded under Forward-carry. `health.zone_why_neighbour_unread` is removed from all six card locales because `68cabfb91f` removed the neighbour gate from `zone_learning.py`.

One owner, `withZoneGroups`, joins the groups the setup layout names to their published rows by id, never by place in a list. The layout's plant lists its zones in the order they are piped, which is another order when some groups go around the valve.

Release note: none until part 3 of the cycle surface and the setup form have landed. No form stores groups yet.

## Head

`466dd22a9dd29dd01e8927aaf499333ead17cf56`

## Decisions a reviewer should see

- **The house keeps a box of its own**, with no pipe to it. The house's own inputs, such as the indoor thermometer and the flow meter, have no group to belong to.
- **No pipe is drawn to a zone whose row says nothing heats it.** The layout editor still draws it, or an edited layout would not match.
- **The process view shares the pump's flow evenly** over the heated groups the pump reaches, marked assumed. The older 40/60 share describes two floors. How flow really parts over groups is not published.
- **A series that is not one value per forecast row is not drawn.** Its times would be a guess.
- **A tooltip lists eight zones and counts the rest.** With 32 it ran past the dialog's foot.
- **A long zone name is cut to its box**; the box's own name keeps it whole.

Limits, not solved here: the process view of a house with very many groups (seen at 32) is drawn whole but too small to read. A chart panned into the past has no recorded line per group, because no recorded entity per group exists yet.

## New places that build markup

None builds a new element of its own. `zoneFacts` gives text lines to the setup box, `healthZoneRow` calls `healthModelRow`, `tooltipRows` adds one row to `tooltipHtml`'s list, and `setupSvgHtml` calls its own `box` once per group. Zone names are escaped where those four write them.

## Duty 1: the fixture is bound to the producer

`tests/zone_rows.py` holds the fixture and the comparison. `tests/features_surface.py` compares it with `ZoneView`, `ZonesView` and `PlanHorizon.zone_temps` in `payload.py` and with what the plan sensor really shows for a horizon that carries `zone_temps`. Nothing is declared today and the check passes. Each step of a series is a number or None. Twenty-four planted differences are each a fault. A second check reads every hold and verdict code out of `zone_learning.py` and `room_history.py` and requires words for exactly those 12 codes across all six card locales.

Two assumptions part 3 has to keep, or the check turns red: `zone_forecast` is a mapping from group id to one value per `forecast` row, and a row's keys are the design prototype's (`group_id`, `label`, `temperature`, `measured`, `heated`, `target_c`, `min_c`, `emitter_kind`, `verdict`, `call_share`).

## Duty 2: sentences left for part 3 to write

None of these is in the tree. The card pictures are not taken again, because the sample house has no groups and its pages are unchanged.

- `README.md`, the model paragraph: "with two zones when you have them, or as many zone groups as you define".
- `docs/dashboard-card.md`, the chart: "A house of zone groups draws one dashed line per group, under the group's own name; one that no thermometer reads is marked (modelled). The hover lists eight and counts the rest."
- `docs/dashboard-card.md`, the setup page: "A house of zone groups has one card per group beside the house's own: its temperature and whether it is measured, its target and lowest temperature, and its emitter."
- `docs/dashboard-card.md`, the process view: "A house of zone groups draws one zone box per group on the branch its layout names, and shares the pump's flow evenly across heated groups on the same branch (assumed)."
- `docs/dashboard-card.md`, the Health page: "A house of zone groups has one row per group whose heat loss is learned separately, showing how often its rooms call for heat or why learning is held."
- `docs/configuration.md` (two-zone model) and `docs/setup.md` (the five house questions): that a house can be split into zone groups instead of two floors. These wait for R12-NZONE-CONFIG-FLOW's form as well.

`ROADMAP.md` says what is missing and names stage A (round 12) and stage B (round 13). `docs/architecture.md` names the new owner and the fixture.

## Text rule (ADR-R12-049)

No sentence of the findings listed in the roster row changes here. D6-s4-01 and D5-s4-18 name the card file; none of their sentences is touched.

## Mutation proof

The new block of `tests/card.mjs` on the base's card fails at its first check, the chart's named traces, and stops there. On the reviewed r2 card (`c530e75d38`), 36 hand-made wrong versions of the added lines were all refused, and seven wrong versions of the series-step condition each failed `tests/features_surface.py`.

At `84ff5979ea`, `tests/card.mjs` failed one check (`zone groups: every reason the learner can give has words here, and no other does`) because `68cabfb91f` removed `neighbour_unread` from `zone_learning.py`. Commit `466dd22a9d` removes `health.zone_why_neighbour_unread` from all six locales, aligning all 12 codes across 6 locales (72 entries).

## Null control

- `node tests/card_drift.mjs origin/main`: identical in all 50 states (`tests/golden/card_claimed_drift.txt` is untouched).
- `python3 tests/comment_ratchet.py --base origin/main`: `long_units_base=1914 long_units_head=1914`, OK (after splitting one >40-word sentence in `tests/zone_rows.py`'s module docstring).
- `tests/features_surface.py`: unchanged producer (`ZoneView` absent) yields zero faults; 24 planted differences each produce a fault.

## Combination matrix (D12)

No Python file under `custom_components/` changes.

| Install | Without groups | With groups, tested in `tests/card.mjs` |
|---|---|---|
| One zone, two floors | identical (50/50 card_drift states) | 1, 2, 3, 5 and 32 groups |
| No valve; valve before every zone; slab around the valve; two tanks on a 4-way valve | identical | each layout with 1, 2, 3 and 5 groups; two tanks from 2 groups on |
| Slab, radiators, no emitter | identical | in turn over the groups; no disc and no pipe for the last |
| Group thermometer reads, or not | does not exist | measured, and "from the model" |
| Two-floor switch still on beside groups | does not exist | the floors' inputs stay in the house's box |
| Light and dark, six languages | identical | 12/12 `health.zone_why_*` codes in all 6 locales |

## Figures

- `python3 tests/features_surface.py`: `ALL 1373 FEATURE CHECKS (surface) PASSED`.
- `node tests/card_drift.mjs origin/main`: identical in all 50 states.
- `python3 tests/structure.py`: passed before rebase on identical Python tree (25/25 ok).
- `python3 tests/doc_claims.py`: 485/486 passed before rebase; the 1 failure was `comment_ratchet` (`1914 -> 1915`), fixed at `84ff5979ea` and re-verified with `comment_ratchet.py --base origin/main`.
- `python3 tests/closure.py no-copies`: no test file defines a symbol production also defines.
- `python3 tests/comment_ratchet.py --base origin/main`: `long_units_base=1914 long_units_head=1914`, OK.
- `python3 tests/plan_view.py`: reason codes, price provenance and slot energy OK.
- `python3 tools/pr/ci_predict.py --base origin/main`: no closures, fast, governance or instrument red predicted against `b4890a49eadb`.

## Red checks

- code-scanning alert 89 (py/redos) at `dev/audit/harnesses/mutant_guard.py:193`: pre-existing on `main`, outside this branch's diff (`_GIT_RESTORES` regex with `(?:-[Cc]\s+\S+\s+)*`, unchanged here). Cheaper detector: CodeQL itself; no local regex-backtracking static check exists in this tree, and `dev/audit/harnesses/mutant_guard.py` is not touched by this PR.
- code-scanning alert 90 (py/redos) at `dev/audit/harnesses/mutant_guard.py:193`: pre-existing on `main`, outside this branch's diff (same `_GIT_RESTORES` regex at line 193, unchanged here). Cheaper detector: CodeQL itself; no local regex-backtracking static check exists in this tree, and `dev/audit/harnesses/mutant_guard.py` is not touched by this PR.

## Unpinned sites

None of this group: it changes no production Python line.

## Forward-carry

- What-if slider step grid (`#3783`, commit `6bf1fbbee7`): omitted from r3 to keep `tests/golden/card_claimed_drift.txt` untouched at the v11.3.2 stamp; re-apply with its 20 claimed states in a follow-up. `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` Carry: R12-NZONE-CARD-DOCS
- The sentences under Duty 2 and the two shape assumptions; and part 3's own test should give the shape check rows its real builder made, since the fixture's are put into the payload by hand. `docs/dashboard-card.md` Carry: R12-NZONE-CYCLE-SURFACE
- The process view draws a pipe with no flow to a zone without an emitter, because `layout_edges` lists an edge to every group. `custom_components/heatpump_optimizer/topology.py` Carry: R12-NZONE-CYCLE-SURFACE
- A group box's Configure button names the group, because no options page owns groups yet. `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` Carry: R12-NZONE-CONFIG-FLOW

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
