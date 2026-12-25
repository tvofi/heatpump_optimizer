Fix review: blocked c621c322a80693cabcc7a4e8fdbca41d5f569032 harness: the shape check passes a zone_forecast whose steps are no numbers, and the card draws no line for it
pending-ci: gate

Round 2, a delta review of 82b033b48a..c621c322. The head was fetched again just before this verdict and had not moved. The delta changes tests and closure recordings only: no file under `custom_components/`, no budget, golden, claim file, version or release note.

Both findings of round 1 are resolved as they were written. One difference of the same class, planted by this review, still passes. No fault was found in the card's code.

## The findings of round 1

### 1. What the plan sensor shows is not compared with the fixture: resolved for every row of that table

I planted part 3 in a separate tree as design 75477dff declares it: `ZoneView`, `ZonesView`, `PlanHorizon.zone_temps`, and both attributes on the space plan sensor. The head's own section of `tests/features_surface.py` ran unchanged against one difference in the sensor at a time.

| Planted in the producer | 82b033b48a, from round 1 | c621c322 |
|---|---|---|
| nothing (null control) | passes | passes, and the whole script passes with part 3 planted: 1148 checks |
| `zone_forecast` keyed by label | passed | fails |
| `zone_forecast` keyed by place, `zone_<id>` | passed | fails |
| `zones` a mapping by id | passed | fails |
| rows say `id`, not `group_id` | passed | fails |
| rows without `temperature` | passed | fails |
| `target_c` renamed, `temperature` None, series one step short | failed | fails |
| new here: a series missing, a series too many, either attribute missing, the series as a list, rows as a tuple, rows in another order than the series | not run | fails |
| **new here: each step a row, `{"t": 0, "v": 20.9}`** | not run | **passes** |
| **new here: each step a word** | not run | **passes** |

Carry: R12-NZONE-CARD-DOCS

### 2. Rows joined by place in the list: resolved

With `.find((r) => r && r.group_id === id) || {}` replaced by `[places.indexOf(place)] || {}`, `tests/card.mjs` now fails, at "a row is matched by its id, whatever its place in the list" and nowhere else. The unchanged card passes the whole script.

Carry: R12-NZONE-CARD-DOCS

## Blocking

### 3. The steps of a series are not read

`_shown_faults` in `tests/zone_rows.py` checks that each series is a list of the right length, never what the list holds. Every field of a `zones` row now has its type checked; the series does not. The declared type of `PlanHorizon.zone_temps` does not cover it: the design projects that column into `zone_forecast`, so the horizon can be right and the shown attribute wrong. The published `forecast` beside it is a list of rows, so a projection to rows is a likely slip.

The card cannot read it. With the fixture's series written as `{"t", "v"}` steps, `tests/card.mjs` fails at its first chart check, "the chart draws one named trace per group". So duty 1 is not met for this shape: part 3 could ship it with the check green and no zone line in the chart.

A fix I tried: in the last branch of `_shown_faults`, also refuse a series unless `all(_is_a(v, float | None) for v in values)`. With it both differences fail, every other row of the table still fails, and the null control still passes. Plant a series of `{"t", "v"}` steps among the red cases.

Carry: R12-NZONE-CARD-DOCS

## Notes, none of them blocking

1. Of 12 mutants of the added lines in `tests/zone_rows.py`, nine fail the section. Two of the nine fail by a KeyError and not by a named check. Three survive: no refusal of an empty `zones` list, of a `zones` that is no list, and of a series that is no list. For the first two a later line refuses the planted case anyway. The third loses its cover because the only planted series of another kind is refused by its keys; a planted series that is a mapping of steps would pin it.
   Carry: R12-NZONE-CARD-DOCS
2. Part 3 should give the shape check rows its real builder made. The body carries this.
   Carry: R12-NZONE-CYCLE-SURFACE
3. The closures now list `tests/zone_rows.py` for the three scripts round 1 named, and nothing was lost from any closure. The recordings of `tests/doc_claims.py` and `tests/entities.py` were made from runs that exited 1. `tests/closure.py` refuses such a recording unless a flag says the run still read every file. That the two runs did so was not checked here.
   Carry: R12-NZONE-CARD-DOCS
4. The body lists `tests/doc_claims.py` as red at the base. At this head it passes here, 488 checks, in a shallow clone.
   Carry: R12-NZONE-CARD-DOCS
5. The body is still at `handoff-wip/r12-nzone-card-docs-body`, not at `handoff-body/r12-nzone-card-docs`. It names this head.
   Carry: R12-NZONE-CARD-DOCS

## Carried over from round 1, unchanged by this delta

Duty 2 is met: the delta adds no user text. The null control over the 992 installs, the pictures, the clone and rule counts, the architecture score and the card's drift were measured at 82b033b48a. The card file is the same at both heads, so they stand and were not taken again. The combination matrix stands for the same reason: no production file moves, so every row's cost and comfort number is the base's. The independent plant was not run.

## What was run at this head

- `tests/features_surface.py`: 1148 checks pass.
- `tests/card.mjs`: all pass, 27 of them named "zone groups".
- `tests/doc_claims.py`: 488 checks pass.
- `tests/entities.py`: had not ended when this was written. Up to there it showed three real failures: the unpinned total, 1431 against 779, which the body names as the base's; and two ancestry checks of the handover that a shallow clone cannot answer.

## Not done

- The full gate and the mutation table: left to CI.
- The red history of the commits below was not read here.
- The harness is the reviewer's own, described above and not committed.
