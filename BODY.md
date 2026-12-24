card: Process view — valves show their open ways, and the view as its own dashboard card

R12-OWNER-PROCESS-FLOW-CARD, tvofi's order of 2026-12-24: "the valves do not correctly show the open flowpath, do that by standard fill of the open parts of the valve", and "make it possible to set up the process flow tab as a standalone dashboard card". The branch holds `handoff-wip/r12-stack-next` at 740a5e5f, as the inbox asked; everything of this group is the one commit on top of that merge. No Python production file changes.

**1. Valves.** A way is filled exactly when the pipe on it is drawn moving. `processValveWays` reads the port's own pipe through `processMoves`, the bound the dashes, the pumps and the balance already use, so a valve and its pipes cannot disagree.

- End position of a mixing valve: an inlet under 0.01 kg/s (0.6 L/min) is closed; anywhere between, both inlets are filled.
- Nothing is filled on a guess: with no flow every way is an outline, and the words say `no flow`, `no reading` (a sensor is assigned and silent) or `not configured` (none is).
- Where today's pipe flow is `assumed` the way is filled as its pipe is drawn, and the words add `(assumed)`. The split between a mixing valve's inlets was called `calculated` with no probe to place the valve; it is `assumed` now.
- The legend and the drawing's spoken label name the open ways, in six languages. The 4-way valve's AB way had no letter; it has one.
- The brief says the base draws one shape. It drew a triangle per way already, but coloured only the diverter's outlet (green or amber), never AB, and nothing on a mixing valve.

**Found on the way, fixed here.** A valve shows what its pipes draw, so wrong pipes had to be right first. The view drew water backwards through the hot-water coil in 166 of 992 plants with the heat pump at rest (which would have filled A and B of the diverter) and in 13 more in any state, and out of a mixing valve's inlet in 4. Only a diverter on hot water now feeds the coil, and no inlet runs backwards.

**2. `custom:heatpump-optimizer-process-card`.** In the same file, in the picker with its own name, description and preview, behind the same duplicate guard. It calls `processPlanHtml`, as the Setup tab does; the Setup | Process switch is untouched. Options: `title`, `space_entity`, `show_stats`. `dhw_entity` is left out: the process view reads nothing from that sensor. It has no control and writes nothing. `PlanCard` now owns what both cards are to Lovelace (config, hass, render on a moved signature); it moved out of the main card.

- Width: a dashboard column is narrower than the window, so the shared window-width rule would shrink the text. The card keeps the readable minimum and scrolls sideways. Picture 4 shows that beside the fitted form, which is too small to read.
- One refresh, median of 40 in Chromium: this card 4.9 ms, the main card 5.4 ms; an update that moves nothing shown costs under 0.1 ms and writes nothing to the page.
- The dashes stop off screen and with reduced motion.

**3. Documentation.** `docs/dashboard-card.md` has the new section, options table and valve reading; README has one line. The card and valve pictures come from `tests/card_browser.mjs` and are held to the card by P40. The picker picture is the real Home Assistant 2026.12.3 frontend with this card and the example plant's readings, taken by hand once: the repository has no route that runs Home Assistant.

Merge note: R12-SEAM-card-visual-F also edits `processRunState`, where this adds `hpWatched`; whoever lands second merges, as the brief says. No size or colour name of that design is needed here.

Pictures for tvofi, on this ref under `pictures/`: 1 valves before and after, 2 and 3 the card in light and dark, 4 phone width, 5 the picker.

Release note:
- The valves in the process view now show which ways are open.
- The process view can be placed on a dashboard as its own card.

## Behaviour per setup

| axis | walked | null control |
|---|---|---|
| plant form | all 992 published plants and the slab shunt, eleven sensor states, heating and hot water: filled = moving | a plant without a valve explains none |
| zones | one and two, all a plant can publish; three to eight wait for R12-NZONE-CARD-DOCS | |
| language | six: legend, spoken label, editor | no key left in English |
| theme | light and dark: open against closed at least 4.5:1 by lightness | |
| card width | 359, 480 and 1240 px | without the card's own width rule the 480 px text falls under 8 px |
| states | no integration, starting, sensor unavailable, one reading missing, cooling, no buffer, two tanks, external hot-water station | another state's drawing is not the Setup tab's |

## Head

`d6aa05d97bb9130a1bb1bbafe8db0fbea959228e`

## Mutation proof

Each mutant applied alone to the card at this head; the unmutated control passes. The valve walk ran over every sixth plant for this.

- the way open whatever its pipe does: "a way is filled exactly when the pipe on it is drawn moving" and eight more red
- the end bound at 0 instead of 0.01 kg/s: "a mixing valve part-way has both inlets open" red
- the fill class dropped: the same walk and "a diverter on hot water fills its B way" red
- the hot-water leg free at rest: "a diverter never shows both legs open while its readings agree" and "no plant and state draws water backwards" red
- the coil of a plant without a diverter left free, and an inlet let run backwards: "no plant and state draws water backwards" red, each
- the unplaced split left calculated: "its open ways are marked assumed" red (it survived the first form of that check, which now reads the house meter)
- a silent heat pump sensor taken as none: "says not configured" red
- the spoken label without the valves: "name the open ways in six languages" red
- the card redrawing on every update: "it draws once" red
- readings left out of the signature: "it draws once" red
- `show_stats` ignored, the editor's key filter removed, the picker entry under the main card's type: each its own check red

## Null control

On the base card the new valve checks are red, the diverter check among them. With the two old `.pv-valve` rules put back in this card, `card_drift` reads all 50 states identical: the main card moves nowhere else.

## Figures

- valve checks and card parity: `node tests/card.mjs`
- widths, contrast, motion, refresh cost and the pictures: `node tests/card_browser.mjs`
- card drift, 49 states moved and claimed, 1 identical: `node tests/card_drift.mjs 740a5e5f5e578543ec35194c3b8c7b0c1f1e7742`
- published plants, 992: `python3 tests/plant_cells.py`
- Architecture score: dS +0.0000 NULL: `python3 tools/audit/archscore/score.py --diff HEAD~1`
- structure ratchet passed, no budget changed: `python3 tests/structure.py`
- the scripts the scope names, all passing: `tests/entities.py`, `tests/features.py`, `tests/doc_claims.py`, `tests/env_drift.py`, `tests/golden.py` and the rest. `tests/entities.py` and `tests/features.py` ran before the last two flow rules went into the card: `python3 tests/entities.py`
- agreement lane, nothing unregistered: `python3 -I tools/policy/agreement_py.py --run`
- the gate scoped to this group's own commit, 13 scripts: `python3 tests/closure.py select --diff HEAD~1 --workdir <dir>`
- prepr, scoped with the code and closure steps skipped by the owner's ruling of 2026-12-23: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`

## Approval

This group's commit touches no policy file. `dev/governance/dimensions/D15.md` and every other governance line in the diff to main come from the merged stack, whose own pull requests carry their approval.

## Red checks

None is this group's: its commit is unpushed and has no run. The merged stack's commits carry these, each answered in the pull request it came from:

- `governance / wave-script` at c70ca3d1a8, `tests / closures` at 03d67b1989 and e3bcf5b88e, `tests / mutation` at 7174152c91, b0c9bc5c12, c93e036913 and the two before, `tests / fast (3.14, 2/4)`, `tests / fast (3.14, 3/4)` and `tests / fast (3.14, 4/4)` at single commits of the stack. No cheaper detector is owed here: `tools/pr/ci_predict.py` predicts no red for this head.
- Caught before the push by `tests/harness_headers.py`: the new links and picture moved the counts in `dev/audit/rounds/round4/D6/claims.md`; regenerated in the same commit.

## Unpinned sites

none: no Python production line changes.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
