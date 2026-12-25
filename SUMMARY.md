# Special cases added from v11.0.0 to v11.1.0: part A5 (setup, services, card)

Range 8178ae9f to 638ef80f. Files: every product file no other part names, 94 Python modules (65 with an item) and the dashboard card.
Census 1423 items (567 Python, 856 card), examined 1423. They form 454 mechanisms (one rule with one reason); the verdict is given per mechanism and each item carries it.

| verdict | mechanisms | items | lines today | branches today |
|---|---|---|---|---|
| KEEP | 337 | 995 | about 2194 | 643 |
| MERGE | 97 | 384 | about 978 | 291 |
| REMOVE | 13 | 23 | about 40 | 18 |
| UNPROVEN | 7 | 21 | about 32 | 11 |

In short: setup, services and the Python modules are mostly sound (148 of 186 kept). The special cases sit in the drawing of the process view: its pipes are placed by a
table that names single pipes and tees, and by branches for one layout each. Of its table rows, hints and tests, 204 single removals do no harm alone, and 133 of them can be made
together with no plant drawn worse by the card's own checks.

## The ten heaviest

A cell is one of the 992 plants of `tests/plant_cells.py`; a bad cell has a pipe on another pipe, a pipe through a part, a slanted pipe or a label on a pipe, by the
card test's own functions. "in" is v11.1.0, "out" is the item taken out, "null" is v11.1.0 drawn a second time.

| item | in | out | null | verdict |
|---|---|---|---|---|
| 1. routing table and its layout tests, card.js:19101 (js3-39 to 49, 145 lines) | 0 bad | all tags out: 992 bad. 133 of its rows, hints and tests out together: 0 bad, 2599 crossings as before | 0 | MERGE |
| 2. fixed list of named tees, :18943 (js3-27) | 0 | 866 bad | 0 | MERGE into the general tee, which no plant reaches today (0 cells change without it) |
| 3. split of the valve's return tee, :19056 (js3-36) | 0 | 119 bad | 0 | MERGE |
| 4. two splits of the top tee, :19013 (js3-33, 34) | 0 | 77 bad | 0 | MERGE |
| 5. split of the bottom tee, :19043 (js3-35) | 0 | 53 bad | 0 | MERGE |
| 6. split for two tanks with a combi tank, :19001 (js3-32); degree split, :19078 (js3-38) | 0 | 13 bad; 4 bad | 0 | MERGE: one split rule for all five. The degree split alone does not yet do it (172 bad) |
| 7. two branches for joined tanks, :18890 (js3-24, 25) | 0 | 3 bad; 2 bad (under 1 %) | 0 | MERGE; the older generic tee beside them runs in no plant (0 cells change without it) |
| 8. second plant builder in the card for an unsaved pump inlet, :20730 (js5-27 to 32, 58 lines, 24 branches) | same pipes as the backend in 126 of 126 cells | no preview before Save (126 cells) | 126 | MERGE: right today, but a hand copy of `process_plant.py` |
| 9. hot-water settle window that grows while the tank falls, dhw_learning.py:161 (py4-17) | 0.40 K of draw nobody drew, over 32 made-up charges | 4.00 K; a plain 30 min window: 0.00 K | real draw: 21.2 K in, 19.6 K out, 21.2 K plain | MERGE into the plain window |
| 10. whose log latch is it, log_latch.py:75 (py3-24, 30 lines) | a reload warns again only for its own entry | 1 of 1206 checks: warns again for another entry's | 0 of 1206 | MERGE: hold the latches per entry |

Smaller ones measured the same way:

| item | out | null | verdict |
|---|---|---|---|
| set-point trusted after 45 s, runs.py:74 (py4-60) | 5 of 325 checks: a pump's own 25 C is stored as the value Off restores | 0 of 325 | KEEP |
| hass that cannot be keyed, issues.py:36 (py2-12) | only a test that passes a stand-in object stops | 0 | REMOVE |
| NaN humidity, open_meteo.py:540 (py4-52) | only the check that pins it; NaN cannot arrive | 0 | REMOVE |
| silent ceiling under an on/off pump's minimum, silent_mode.py:96 (py4-62) | no check goes red (1206 and 459): the rule is sound, nothing pins it | 0 | MERGE with no_level_left, add a check |
| one reader of the live mode, entity.py:496 (py3-07) | architecture score falls by 1.22 | 0 | KEEP; I had first judged it REMOVE |
| mass-balance figure, card.js:20641 (js3-65, js5-21) | nothing: it prints 0.00 kg/s in every cell and state | 0 | REMOVE |

## Removals and merges, one group per fixer

Lines and branches are what the group holds today. Only group 1 is measured as a saving.

1. **Dead or without effect** (13 mechanisms; `patches/removals.patch`: 10 lines added, 54 deleted). py2-12, py3-06, py4-52, js3-12, js3-21, js3-30, js3-37, js3-65, js4-05, js4-14, js4-22, js4-54, js5-21.
   All together: pipes, boxes and labels are the same in 992 of 992 cells, architecture score unchanged, ratchet green. Two card checks fail: the fingerprints of the owner's drawing, since the frame round one pump and
   the 0.00 figure are gone; they need the owner's look. Two Python checks pin the removed code and go with it.
2. **Pipe routing of the process view** (27 mechanisms, about 378 lines, 128 branches). First the 133 parts of `patches/routing_table_reduced.patch` (52 rows, 39 hints, 42 tests); then one rule for the splits, one for the pipe's shape
   (from the faces of its two ports), one for its end. The reduced card passes every card check but the same two fingerprints. All 992 drawings move, so it needs a look before it lands.
   A first joint removal of 140 parts put a caption on a pipe in 4 cells; the rules for the hot-water return stay for that reason.
3. **Typed positions in the placement table** (10 mechanisms, about 109 lines): js3-04, js3-05, js3-18, js3-20, js3-50, js4-02, js4-36, js4-46, js4-55, js4-60.
4. **Texts that dodge each other by hand** (10 mechanisms, about 32 lines, 22 branches): every text is a label box, and the drawing covers its boxes. js4-07, js4-08, js4-24, js4-29, js4-32, js4-40, js4-41, js4-52, js4-66, js5-07.
5. **Second plant builder** (js5-27 to js5-32, 58 lines, 24 branches): the backend publishes the pipes of both answers.
6. **Card lists and rules written twice** (16 mechanisms, about 110 lines): js1-11, js1-18, js2-01, js2-09, js2-12, js2-13, js2-22, js3-52, js3-61, js4-28, js4-33, js4-37, js4-58, js5-03, js5-18, js5-53.
7. **Setup and services** (12 mechanisms, about 134 lines): py1-02, py1-10, py1-12, py1-19, py1-28, py1-31, py2-02, py2-06, py2-08, py2-23, py2-24, py3-19.
8. **State held per entry** (py2-11, py3-24, about 52 lines, 13 branches): notice ids and log latches that carry their entry need neither the holder table nor the search for an owner.
9. **Figures with two owners** (14 mechanisms, about 105 lines, 25 branches): py3-09, py3-13, py3-15, py3-18, py3-23, py3-31, py3-37, py4-09, py4-17, py4-42, py4-46, py4-57, py4-62, py4-65.

The general rule for each is in the column `general_rule` of `mechanisms.tsv` and `table.tsv`.

## Not proven

Six learner rules state no number in the commits I read: py2-10, py3-34, py4-16, py4-31, py4-32, py4-38. I did not measure them.
The seventh, py4-66 (a step is pre-heating only if the room ends it warmer), I took out: no check goes red (1206 and 459), so nothing shows how many reasons it changes. `UNPROVEN.md` has the exact line to take out and the command for each.

## Null controls

- Five items I took for sound pass the bar: the room report with no room (raised before, now empty), a damaged stamp (raised before, now none), True against 1 (one setting before, now two), all in `logs/null_control.log`;
  the 45 s wait (5 of 325 checks); the tees as such (985 of 992 cells bad without them).
- A needless branch planted in the routing changed 0 of 992 cells and comes out as REMOVE.
- The same card drawn twice differs in 0 cells. The untouched tree passes all 325, 459, 637, 1206 and 234 checks, the card test and its browser test.

## Limits

- **The bar's letter.** It asks for safety, data, hot water, a crash, a Home Assistant contract, or a measured 1 %. 76 of the 337 kept mechanisms meet that by reason. 155 are kept because without them a wrong or missing figure or text is
  shown, which the bar does not name; I read it from decision 0018's perfect results for D4 and D8. 102 are one owner in place of copies and 4 are typing only: no special cases. If the owner wants the bar to the letter, the 155 are the list to go through (`bar` column).
- The reasons and effects of items without an arm are read from code and commits, not run. Facts were gathered by helper agents over the whole census; the verdicts are mine. I read the heaviest code myself, not every line.
- The census counts conditions by their text over the whole component, so a moved condition with a new text counts as added. Lines and branches per mechanism are approximate.
- The 992 cells are plants, not installs: a share of cells is no share of users. Overlaps are measured; whether a drawing is easier to read is not.
- `tests/entities.py` ended with exit code 1 on the untouched tree in this box (38 minutes under load), so it was not used for any arm.
- FAIL lines of `debug_collect.py` named a16 are its own planted cases; the untouched run passes.

## Also seen (read, not run, unless said)

- button.py:276: the debug button is switched off at first registration when no collection runs, and nothing switches it on later. Taking the rule out (group 1) ends it.
- issues.py:179: the recovery line says "Tibber" for a price entity too.
- assistant.py:642: a refused choice is shown under its raw key, not its label.
- config_flow.py:2522: the comment names keys that are no longer in the set below it.
- card.js:10627 and 10793: a renamed plan sensor without attributes is taken for a wrong one, and the first sensor of that kind by name takes its place, which may belong to a second heat pump. It depends on what Home Assistant keeps on an unavailable sensor.
- card.js:19040 on: the general tee and the older joined-tank tee are reached by no plant, so no test drives them.

## Files

`facts/` what the helpers collected per mechanism and `verdicts.txt` the verdicts, which `build.py` joins; `table.tsv` one row per census item; `mechanisms.tsv` one per mechanism; `census.py`, `census_card.cjs` the census; `harness/` the measurements; `patches/` each arm; `logs/` results.
Census: `python3 census.py <v11.0.0 tree> <v11.1.0 tree>` and `ACORN=<acorn module> node census_card.cjs <old card> <new card>`.
