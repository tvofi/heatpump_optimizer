Fix review: merge d6aa05d97bb9130a1bb1bbafe8db0fbea959228e

pending-ci: gate

Read: the one commit over 1c9a7fddf0. The stack under it is reviewed under its own members; the merge that made it has no hand resolution. Nothing blocks on code, tests or harness. The merge waits until tvofi has seen the pictures, by the coordinator's order.

## Seen with my own renderings, in light and dark

- **Valves.** Diverter on heating, on hot water, stopped, with sensors unavailable, and with none configured. 4-way valve part-way, at either end, stopped, unavailable, not configured, and with no probe to place it. 3-way valve part-way, stopped, unavailable and assumed. In every picture a filled way has a moving pipe and an outlined way has a still one, and the words under the drawing name the same ways. Open and closed differ by lightness alone.
- **Unknown.** A valve with no reading is outlined and the words say so. It looks like a closed one in the drawing; only the words tell them apart, as the brief asks.
- **The card.** At 375 px the page itself does not scroll sideways; the drawing keeps its size and scrolls, with the hint above it. Without the integration, with an unavailable sensor, with no plant and while Home Assistant starts, it says what is missing. Two cards on one page draw the same picture.
- **Languages.** The new words are there in all six, with nothing left in English.
- **The Setup tab.** Its Setup page is identical to the base, text and size, in 96 of 96 combinations of theme, language, plant and width. The Process page keeps its switch and its BETA mark; it differs only where the plant has a valve.
- No page or console error in any rendering.

The editor form was not rendered: `ha-form` exists only inside Home Assistant. The tests drive its fields, its labels in six languages and what it writes. The picker I saw only as the picture in the documentation.

## Read in the code

- Pipes, pumps and valves share one bound, `processMoves`, so a valve cannot disagree with its pipe.
- The card and the Setup tab call the same `processPlanHtml`; there is no second renderer. The card has no control and writes nothing.
- The shared base class keeps the main card's order of work: language, translations, start-up timer, signature, draft, render.

## Run

`tests/card.mjs` at this head: exit 0, all checks passed, the valve walk and the process card sections among them. My own renderings: 26 valve pictures in each theme, four cards at 375 and 520 px, the empty states, five languages, and the 96 Setup comparisons at both ends.

Not run here: `tests/card_browser.mjs`, `tests/card_drift.mjs`, `tests/doc_claims.py`, `tests/structure.py` and the full gate.

## Notes

- Note: `docs/dashboard-card.md` says a valve whose sensors give nothing reads `no reading` or `not configured` and is never filled on a guess. A 4-way valve in a plant with no sensor configured at all reads `Open B + AB (assumed)` and is filled, because the house pump is assumed to run. The code follows the brief; the sentence should say that this holds for a diverter, and that a mixing valve is then marked `(assumed)`. Carry: R12-NZONE-CARD-DOCS
- Note: on the `slab_shunt` layout the floor shunt shows A and B open with the water leaving through B, and AB closed. The base draws the same flow, and the new words now state it. No user can choose this layout today. The fix for backward flow covers the mixing valve's inlets only. Carry: dismissed: the layout is not selectable, sent to dispatch for whoever models it
- Note: `process-card-picker.png` is made by no script in the repository, so nothing tells when it goes stale. Carry: dismissed: it is a picture of Home Assistant's own dialog
- Note: no body for this change was on origin when I read it. Carry: dismissed: the opener writes it
