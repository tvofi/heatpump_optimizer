Marks the Setup tab's Process (Process Flow) schematic view as **BETA** and notes its scheduled Round 12 visual and hydraulic redesign (`R12-OWNER-PROCESS-FLOW-OVERHAUL`).

- `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`: adds `"process.beta": "BETA"` to all six `STRINGS` dictionaries (`da`, `de`, `en`, `fi`, `nb`, `sv`), adds `.pv-beta` styling using bare theme tokens (`--hpo-warn` on `--hpo-warn-bg`, `--hpo-radius-pill`, `--hpo-text-xs`, `--hpo-space-1`, `--hpo-space-2`), and renders `<span class="pv-beta">BETA</span>` inside the `Process` tab button of `processSwitchHtml` (shown only when `topo.plant` is published).
- `README.md` and `docs/dashboard-card.md`: add a concise notice stating that the Process Flow view is **BETA** and scheduled for visual and hydraulic redesign in Round 12 covering mockup fidelity, pipework routing, closed-circuit hydraulics, and full telemetry density.
- `tests/card.mjs`: asserts the `BETA` badge renders inside the `Process` tab button when `topo.plant` exists and is absent when no plant is published.
- `tests/doc_claims.py`: adds two single-match `STATELESS_EXEMPT` entries for the forward-looking Round 12 redesign notice in `README.md` and `docs/dashboard-card.md`.

No version files (`VERSION`, `manifest.json`, `RELEASE_NOTES.md`) or `tests/structure_budgets.json` entries are modified.

## Head

95c609277fc6b021096b4bbd180ce3484c68826d

## Mutation proof

Before removing the inline hex fallbacks on `.pv-beta` (`color: var(--hpo-warn, #8a5a00); background: var(--hpo-warn-bg, #fbf1de);` -> `color: var(--hpo-warn); background: var(--hpo-warn-bg);`), `tests/card.mjs`'s `process view control (4)` check failed on both declarations because the process view CSS block forbids `#hex` literals:

- `FAIL  process view control (4): the view's CSS paints only --hpo tokens, its type, strokes, dashes and motion are the card's` (`['.pv-beta color: var(--hpo-warn, #8a5a00)', '.pv-beta background: var(--hpo-warn-bg, #fbf1de)']`)

Before adding `<span class="pv-beta">`, `node tests/card.mjs` failed on:

- `FAIL  process view switch: Process tab carries the BETA badge only when a plant is published` (`1 CARD CHECK(S) FAILED`)

For `tests/doc_claims.py`, the exemption guard was exercised by adding an unexempt `Round 13 test.` line and a duplicate `visual and hydraulic redesign in Round 12` line in an in-memory probe of `README.md`; both triggered findings (`README.md:1331: 'Round 1' | Round 13 test.` and `exemption README.md: 'visual and hydraulic redesign in Round 12' matches 2 times, not once`).

## Null control

- On unmodified `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, `processSwitchHtml` omits `.pv-beta` and `tests/doc_claims.py` flags both `Round 12` lines under `R10-USER-DOCS-FINAL` (`475/476` passed before the `STATELESS_EXEMPT` entries).
- Without `topo.plant`, `modeSwitch` is empty, so neither the switch nor `.pv-beta` renders.
- After removing the inline hex fallbacks in `.pv-beta`, `process view control (4)` and `cardStyleBlock` pass for both light and dark themes (`ALL CARD CHECKS PASSED`).

## Figures

none

## Red checks

Pre-existing baseline failure outside this diff:

- `tests/card_drift.mjs` exits 1 with `FAIL: ... has no custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` at both `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` and `origin/main` (`4942e7ed6054`), because `showAt()` calls `execFileSync` without raising `maxBuffer` past the 1 MiB default while `heatpump-optimizer-card.js` is 1,114,050 bytes.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
