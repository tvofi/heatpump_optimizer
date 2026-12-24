**An open way of a valve has the colour of its pipe.** R12-PROCESS-VALVE-COLOUR, size S, ordered by tvofi on the pictures of the process view: "instead of black I want the valve full to be a similar color to the adjacent pipes (temperature dependant)".

What changes for the user, in the Setup tab's Process view and in the process card, which share one drawing:

- Each open way of a valve is filled in the colour of the pipe that meets it, so a mixing valve shows a hot inlet, a cooler one and the mix in three colours. Pipe and way take it from one function and one temperature.
- Without a temperature the pipe is neutral grey, and so is the way. A closed way is an empty outline, as before.
- The outline of an open way is the dark grey of the other symbols, no longer black.
- The legend says so in English, Swedish, German, Finnish, Norwegian and Danish, and so does `docs/dashboard-card.md`; its four pictures of the process card are taken again.

A filled way is never drawn pale: a way is open only where its pipe is drawn moving.

stacked on ef96c477829cbb93eaccacfc363367b79ff21369 (`handoff/r12-fix-card-visual-f`).

Release note:
- The open ways of a valve in the process view have the colour of their pipes, by temperature.

## Head

`dec1f2eb21c85b3a0a2b6d2068c3b9f2385d73b4`, merge base with `origin/main` 4230235afb. To read this part alone: `git diff ef96c477829c dec1f2eb21c8`.

## Mutation proof

Failing test first: the new checks on the base's card, `node tests/card.mjs`:

4 checks fail:

- process view (a) golden: the owner cell's view in both themes
- process view valves: every open way has its own pipe's colour, the pipe's neutral grey where no temperature reads, and a closed way none
- process view valves: a diverter's open ways turn from the 30 °C pipe's colour to the 50 °C pipe's, and its closed way stays unfilled
- process view valves: a mixing valve shows each open way in its own pipe's colour

By hand, on the head's card: a closed way painted too: 3 checks fail (the golden, "every open way ...", the diverter). Every way in the first way's colour: 3 checks fail (the golden, "every open way ...", the mixing valve).

## Null control

- With the ways' paint and the legend's words for it taken out, the owner plant's drawing has the old digests, 69054196f2aecb3c and 3a83f64a2846ee81: nothing else in it moved (`node tests/card.mjs`, a check of its own).
- `node tests/card_drift.mjs ef96c477829c`: 49 states move, all by the one stylesheet rule `.pv-valve.flowing`; with the old rule put back the texts are identical.
- D12: 27610 valves over every plant and state of the test's walk, four-way and three-way mixing valves, the diverter and the slab shunt, with and without a reading.

## Figures

- `node tests/card.mjs`: all pass.
- `node tests/card_browser.mjs`: all pass.
- `node tests/card_drift.mjs origin/main`: 49 states moved and claimed, 1 identical.
- One browser check asked for 4.5:1 in lightness between an open and a closed way, which black met. The ramp's colours give less, so it now asks 3:1 for the fill, the bound WCAG 1.4.11 sets for graphics, and 4.5:1 for both outlines. `tests/card.mjs` checks 3:1 for every colour from 10 to 65 °C, in both themes.

## Red checks

pending-ci: gate. The scoped suites features, entities, doc_claims, frontend and harness_headers are queued in the cloud at this head and not read yet.

## Unpinned sites

None: no Python line changes.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
