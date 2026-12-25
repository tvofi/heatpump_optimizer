**Every rule the dashboard card uses is written in one place.** R12-OWNER-CARD-MODULES, part C of the approved design (`design/r12-owner-card-modules` at `5845efefc448`, approved at `7ff69b01967e`). The card stays one source file. A service call, what is said of its outcome, and some forty rules of what the card reads and draws had two to some sixty copies each; each now has one owner. The counter goes from 47 repeated blocks to 40. No text, service call, payload, markup, style or draft rule changes.

Built on `handoff/r12-nzone-card-docs`, whose repaired head `c530e75d38` is merged in. The design plans two pull requests; the job names one ref, so the two parts are two commits, each whole without the other: `5b4a43f2a4` (calls and outcomes) and `27f6d0efeb` (reads and drawing). The owners are listed in the design.

Release note: none. Nobody sees a difference.

## Head

`390da1ca9183a6c5db13dda9c4fc7b7735fc7f17`.

## What a reviewer should see

- **Two orders move, with no draw between.** A layout save clears the edit before its status text is set. The picker's `assign` looks the status line up after the render instead of before the call (the verdict's N3); it is the better order, since the render builds the line anew.
- **N1 and N2 are done.** The comment left over `whyClock` is gone, and `windowFieldsHtml` and `removeWindowHtml` stand above the What-if panel's own comment. The same fault at `isEntityId`, between `parseConfig` and its comment, is repaired too.
- **Added to the design**, from reading the zone groups' card by the design's test (a change to one obliges the same change to the other):
  - `isUnheated(row)`: that nothing heats a zone group was written at four sites, all in that card.
  - `processZones(plant)`: the plant's zones, four sites.
- **Left out of the design's script**: `pressedDraft` no longer stops the press itself, because `onSlotEdit`, which it calls first, does. The mutant that removed it could not be told from the original.
- **Read there and left**: `row.measured` is a published yes or no, read at four sites that say different things of it (a trace's name, a box's line, a Health sentence, a drawn reading). A group looked up by its place (two sites) and `(topo || {}).groups || []` are plain lookups.

- **One red of the base is repaired here.** `tests/features.py` (#546) found the house's box in no `box(..)` call, because the zone groups' card chose between two lists there. The list is the same in every case and is now written in the form the check reads (`acab636346`).
- **The text scope D5 s8 stood one unit over its cap at the base** and is at the cap now: comments of `tests/card.mjs` that only said what their checks say are gone, two of them older than this group (`390da1ca91`).

## Alternatives

Those of the design's own section: one sender for every service call (the outcomes differ), stopping at the reviewer's three rules (leaves the class open at some 30), and going on to 0 by the counter (code shaped for the counter).

## The two numbers asked for

- By the counter: 40 repeated blocks and 12 repeated rules, from 47 and 12. The design's `proto/stays.md` gives the reason for each.
- Real repetitions the search found and that are left: 1, the style rule shared by `.health-row` and `.fact-inbox-row`. Joining them moves the style text in all 50 states of `tests/card_drift.mjs`. This counts what was found and proves nothing about what was not.

## Mutation proof

The two new blocks of `tests/card.mjs` on the base's card: 42 checks fail, one for each rule at the number of places it had, for example `the card writes the rule for calling a service of this integration once`, 14 places, not 1.

Wrong owners, one at a time:

- Against the two new blocks alone, on the merged card, all refused: the 13 the design found surviving, round 1's `send`, `laneHit` and `pressedDraft` (reads no fields), and three of mine (`isUnheated`, `processZones`, another service domain).
- Against the whole of `tests/card.mjs`, for those the older checks hold:

```
killed   storedPositions ignores the store | FAIL  a published position moves the box it names
killed   callOwn never asks for the answer | FAIL  UX-HEALTH H: the collection status is asked of debug_collect with a response, for this entry
killed   say drops the tone | FAIL  a refused simulation ("invalid_windows: bad") reads the en no-answer line, not the server's text
killed   gradeText drops the reason | FAIL  and says the unmeasured part has no evidence, not zero
killed   derivedStatId ignores the older suffix | FAIL  savings tab draws the estimated current-month row
killed   layout save leaves the editor open | FAIL  and the editor closes once the write is away
killed   layout save closes the editor on a refusal | FAIL  and the editor stays open with the drawing intact
killed   attrsOf is always empty
killed   unread ignores a restored state | FAIL  startup phase 1 (NOT_RUNNING, both restored): the body says Home Assistant is starting, DHW line suppressed
killed   clampNum has no upper end | FAIL  a very wide dialog does not turn the legend into a headline
killed   isDrawn ignores the legend | FAIL  toggling a series changes the chart
killed   touches counts ends that only meet | FAIL  a crowded lane draws one shared target carrying its members
killed   hitSize never grows | FAIL  a pipe in the layout editor takes the pointer across 24 px at 375 px (mouse, D4-s1-01)
killed   _shareLeft runs the other way | FAIL  boost: the bar starts at the share left
killed   isEntityId takes any text | FAIL  process card: each of its options is refused with the main card's words when malformed
```

## Null control

Base of every comparison: the zone groups' card, whose card file is the same at `c621c322a8` and `c530e75d38`.

- `node tests/card_drift.mjs c530e75d38cab4a3b7cd340d8b4005b6c9069296`: identical in all 50 states. Both claim files are the base's byte for byte.
- `tests/card.mjs` as it was, on the base's card and on each part of the change, before the notes were worked in: the same 2396 checks pass, by name.
- `proto/render_matrix.mjs` at `1d2507af7fc8` (`handoff-wip/r12-owner-card-modules-probes`: M5's two probes with the zone groups' rows added): 2319 cells, 769 distinct before and 880 with the 224 new cells, 0 different. Its controls differ: `--perturb` in 191 cells; a card that forgets the stored box positions in 32, all of them zone cells with positions set.
- `proto/gestures.mjs` there: `RESULT gestures=1849 ruled=0 different=0 threw=0 vacuous=0 zones=1118`. With `--perturb`: `RESULT gestures=426 ruled=9 different=149 threw=0 vacuous=0 zones=69`. One press is left out: Tidy at 32 groups, see Forward-carry.

## Combination matrix (D12)

The rows are the design's, taken from the code by the render matrix and the gestures, plus the row for zone groups it left owing (R3).

| Install | Result |
|---|---|
| Buffer tank x wood, other or no extra heat x mixing valve x no hot water, tank, combi x one or two zones | markup byte-identical |
| Each optional sensor live, unavailable, unknown, not assigned | markup byte-identical |
| Plan sensors present, missing, waiting | markup byte-identical |
| Plans, quiet and weekly windows, wood fuel | markup byte-identical |
| English, Swedish, German; the other three languages | byte-identical; the three others use the same code and their dictionaries are untouched |
| 1, 2, 3, 5 and 32 zone groups, each layout they can have, stored box positions set and unset | markup byte-identical |
| Emitter kinds, heating or cooling, actuators | in the process view's cells and in `tests/card.mjs`, unchanged |

No setup is worse: no Python file under `custom_components/` changes and no payload or service argument does, so hours under the minimum, overshoot, cost with the store's end heat priced, starts and hot water have no input that moves. The independent plant would run the same program twice and was not run.

## Architecture score

dS +0.2274, IMPROVES: `card_clone_copies` alone moves. `tests/ci_budgets.json` records it down. No budget is raised.

## Figures

- `python3 tools/audit/archscore/score.py --diff c621c322a80693cabcc7a4e8fdbca41d5f569032`: dS +0.2274, `card_clone_copies` 47 -> 40.
- `node tests/card.mjs`: all checks pass; 58 of them are new.
- `node tests/card_browser.mjs`: all checks pass, on the merged card. No committed picture moves.
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`, `python3 tests/arch_score_head.py`, `python3 tests/deployment_shape.py`, `python3 tests/plan_view.py`: pass.
- `python3 tests/features.py`: ALL 6489 FEATURE CHECKS PASSED.
- `python3 tests/entities.py`: 2 of 3357 ENTITY CHECKS FAILED. The freeze of `tests/features.py` holds.
- `python3 tests/mutation_table.py --scope changed`: refuses to run here and at the base alike, on the stale pin named under Red checks.

## Red checks

Each is the base's, was read there too, and is named in its body:

- `tests/structure.py`: `module_excess_loc` 19939 against 19930.
- `tests/doc_claims.py`: two long comment sentences in `zone_groups.py`, which this group does not touch.
- `tests/entities.py`: "the unpinned total may only fall", 1431 against the recorded 779, the same 1431 at the base; and P10, the fuse advisor's what-if.
- `tests/harness_headers.py`: 3 of 119, the pin of `duty_switch_seeded_descent.py` and two printed results of a round 4 harness; `prepr.sh` reads the first as `inline walks`.
- `ledger` and `mutation`: the stale pin on `_multi_start_minimize` in `optimizer.py`, and the unpinned sites of the Python lines below this group.
- `budget-raise-gate`: the batch below raises a cap in `tests/features_frozen_budgets.json`. This group raises none.
- `governance / wave-script`, AGREEMENT UNMERGED, and `prepr.sh`, merged tree: main conflicts with the base in the card file. The base is the one the orchestrator named, so main is not merged here.
- `prepr.sh`, carry: it reads the round 11 roster, which does not hold R12-NZONE-CYCLE-SURFACE; the round 12 roster does.
- `prepr.sh`, no version edit: the batch carries main's 11.0.8 stamp.

The cheaper detectors are those scripts. The red history of the commits below was not read here; the pull request's own check reads it.

## Unpinned sites

None of this group: the ledger reads Python, and no production Python line changes. The tree's total is 1431 before and 1431 after.

## Forward-carry

- **Tidy in the layout editor does not finish on a house with many zone groups.** `layoutArrange` tries every order of a column's boxes; its comment says at most 72. The base's card does the same: 44 ms with 2 groups, 8 s with 5, no answer in 30 s with 7, 8, 9 or 10, out of memory with 32 (the control: 2 groups). No form stores groups yet, so nobody can meet it today; it has to be bounded before one does. Not built here, because this group changes no behaviour. `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` Carry: R12-NZONE-CYCLE-SURFACE
- `.health-row` and `.fact-inbox-row` are one style rule, for the next change to the stylesheet. `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` Carry: dismissed: the design leaves it to whichever change next moves the stylesheet, and no such group is planned

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
