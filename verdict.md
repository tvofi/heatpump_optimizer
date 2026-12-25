Fix review: blocked 82b033b48a44e8c6d75f972cd185942fea66e6a0 harness: the shape check passes five producer shapes the card cannot read, zone_forecast under other keys and zones rows of another shape
pending-ci: gate

Round 1. The group's own patch was read: the head against the merge of a979a641fa and d552bf0de7 (tree c44ef949d3). The head was fetched again just before this verdict and had not moved.

Both blocking items are in the tests. No fault was found in the card's own code.

## Blocking

### 1. Duty 1 is half met: what the plan sensor shows is not compared with the fixture

`shape_faults` in `tests/zone_rows.py` compares the declared types well. Of what the sensor shows it reads only the length of each `zone_forecast` series. Its fault text says "under each group's id", but it never reads the keys, and it never looks at the shown `zones`.

I built part 3 in a separate tree as design 75477dff declares it: `ZoneView`, `ZonesView`, `PlanHorizon.zone_temps`, and both attributes on the space plan sensor. The head's own section of `tests/features_surface.py` then ran unchanged against one difference at a time.

| Planted in the producer | The head's check | What the card then does (house of three groups) |
|---|---|---|
| nothing (null control) | passes | three named traces, every box with its facts |
| `target_c` renamed `target` | fails | not run |
| `temperature` may be `None` | fails | not run |
| an extra field | fails | not run |
| series one step short | fails | not run |
| `zone_forecast` keyed by label | **passes** | no zone line in the chart |
| `zone_forecast` keyed by place, `zone_<id>` | **passes** | no zone line in the chart |
| `zones` a mapping by id | **passes** | boxes and lines named g0, g1, g2, no fact in any box |
| rows say `id`, not `group_id` | **passes** | the same |
| rows without `temperature` | **passes** | no temperature in any box |

The key by place is a likely slip: `learner_progress` is keyed that way, and the design's carry names both in one sentence.

A fix I tried: in `shape_faults`, when `zones` is shown, require a list whose rows have exactly `ROW`'s keys and types, and require `zone_forecast`'s keys to equal the rows' `group_id`s. With it all nine differences fail and the null control passes. Plant at least one difference of each kind among the red cases.

The check feeds `zones` into the payload by hand, so it cannot see a builder that fills the rows wrongly. That builder does not exist yet; see note 1.

Carry: R12-NZONE-CARD-DOCS

### 2. A surviving mutant: rows joined by place in the list

In `withZoneGroups`, replacing `.find((r) => r && r.group_id === id) || {}` with `[places.indexOf(place)] || {}` passes the new block of `tests/card.mjs`. The function's comment and the body both say a row is matched by id and never by its place. Every fixture publishes its rows in the layout's order, so nothing tests that. One case with the rows reversed closes it.

My other 12 mutants of the added lines are all refused: a short series drawn, the modelled mark dropped, an unheated zone piped, the editor losing that pipe, the floors' inputs lost from the house's box, flow to an unheated zone, flow shared over all zones, the tooltip's cap off by one, a held reason given twice, the panned scale without the zones, a model figure shown as a reading, and the old slider step. They ran against the new block and the slider check alone; the unchanged card passes there.

Carry: R12-NZONE-CARD-DOCS

## Notes, none of them blocking

1. Part 3 should call the shape check with rows its real builder made, not with the fixture's.
   Carry: R12-NZONE-CYCLE-SURFACE
2. `tests/closures.json` is under-scoped for `tests/zone_rows.py` by the fixer's own prediction (`tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`). The orchestrator says the recording is under way. It was not on the branch at this head.
   Carry: R12-NZONE-CARD-DOCS
3. The body is not at `handoff-body/r12-nzone-card-docs`, which does not exist. I read `handoff-wip/r12-nzone-card-docs-body`; it names this head.
   Carry: R12-NZONE-CARD-DOCS
4. The head conflicts with main in the card file. The base has the same conflict in the same file, and the brief names that base. Both claim files resolve.
   Carry: dismissed: inherited from the named base

## Duty 2: met

No user text presents the entities as present. `README.md`, the pages under `docs/`, `strings.json`, `en.json`, `services.yaml` and the release notes do not name them. `ROADMAP.md` lists them under "Needs first". `docs/architecture.md`, a developer page, describes the card's code. The card's new strings are drawn only for a house whose layout has groups.

## What was measured

- Null control: all 992 installs of `tests/plant_cells.py`, each with the card, the setup page and the Health page, in Chromium with a frozen clock. 2976 drawings, 0 different from the base, none thrown. A planted house of three groups is seen as different in every run.
- `tests/card_drift.mjs` against the base: 20 states moved and claimed, 30 identical.
- `tests/card.mjs` passes in full at both ends. `tests/features_surface.py` at the head: 1147 checks pass.
- `card_clone_copies` 47 and `card_rule_copies` 12 at both ends. Architecture score: dS +0.0000, NULL. No budget file, version or release note is touched.
- `n_step_grid.py`: `seams_card` 3 at the base, 0 at the head.
- Pictures: every house in the fixture drawn on the plan, setup and Health pages, on a desktop and a phone, light and dark. No page error, and no box title runs outside its box. Eleven pictures of three houses were looked at: one box per zone in view, no pipe to the unheated one, readable in both themes. The lowest zones fall below the picture. On a phone the drawing scrolls sideways, 560 wide in 327, the same as two floors at the base.

## Combination matrix (D12)

The body's matrix is accepted. The patch changes no Python file under `custom_components/`, so the plan, and with it every row's cost and comfort number, is the base's. I did not run the independent plant for that reason. The rows without groups are the 992 installs above. The rows with groups are the fixture's 16 houses: 1, 2, 3 and 5 groups over the four layouts, two tanks from two groups on, and 32 groups without a valve.

## Not done

- The full gate and the mutation table: left to CI.
- The red history of the commits below was not read here.
- The harness is the reviewer's own and is described above, not committed.
- `tests/card_browser.mjs` was not run.
