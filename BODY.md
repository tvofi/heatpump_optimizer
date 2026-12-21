Marks the Setup tab's Process (Process Flow) schematic view as **BETA** and notes its scheduled Round 12 visual and hydraulic redesign (`R12-OWNER-PROCESS-FLOW-OVERHAUL`).

- `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`: adds `"process.beta": "BETA"` to all six `STRINGS` dictionaries (`da`, `de`, `en`, `fi`, `nb`, `sv`), adds `.pv-beta` styling using bare theme tokens (`--hpo-warn` on `--hpo-warn-bg`, `--hpo-radius-pill`, `--hpo-text-xs`, `--hpo-space-1`, `--hpo-space-2`), and renders `<span class="pv-beta">BETA</span>` inside the `Process` tab button of `processSwitchHtml` (shown only when `topo.plant` is published).
- `README.md` and `docs/dashboard-card.md`: add a concise notice stating that the Process Flow view is **BETA** and scheduled for visual and hydraulic redesign in Round 12 covering mockup fidelity, pipework routing, closed-circuit hydraulics, and full telemetry density.
- `tests/card.mjs`: asserts the `BETA` badge renders inside the `Process` tab button when `topo.plant` exists and is absent when no plant is published.
- `tests/doc_claims.py`: adds two single-match `STATELESS_EXEMPT` entries for the forward-looking Round 12 redesign notice in `README.md` and `docs/dashboard-card.md`.
- `tests/golden/card_claimed_drift.txt`: claims the 49 `card_drift` states moved by adding `.pv-beta` to `cardStyleBlock` (`editor_schema` renders no card stylesheet and stays identical), under `# claims-for: 11.0.0` matching `VERSION`.
- `tests/card_drift.mjs`: raises `MAX_BUFFER` (`64 << 20`) on `git`, `showAt`, and `diffText` `execFileSync` calls and rethrows `ENOBUFS` in `showAt` so reading the >1 MiB dashboard card source (`1,114,050` bytes at `origin/main`) no longer fails above Node's 1 MiB default buffer.

No version files (`VERSION`, `manifest.json`, `RELEASE_NOTES.md`) or `tests/structure_budgets.json` entries are modified.

## Head

791146bd7b0adbb04f240f85c8180b16cb113061

## Mutation proof

Before removing the inline hex fallbacks on `.pv-beta` (`color: var(--hpo-warn, #8a5a00); background: var(--hpo-warn-bg, #fbf1de);` -> `color: var(--hpo-warn); background: var(--hpo-warn-bg);`), `tests/card.mjs`'s `process view control (4)` check failed on both declarations because the process view CSS block forbids `#hex` literals:

- `FAIL  process view control (4): the view's CSS paints only --hpo tokens, its type, strokes, dashes and motion are the card's` (`['.pv-beta color: var(--hpo-warn, #8a5a00)', '.pv-beta background: var(--hpo-warn-bg, #fbf1de)']`)

Before adding `<span class="pv-beta">`, `node tests/card.mjs` failed on:

- `FAIL  process view switch: Process tab carries the BETA badge only when a plant is published` (`1 CARD CHECK(S) FAILED`)

For `tests/doc_claims.py`, the exemption guard was exercised by adding an unexempt `Round 13 test.` line and a duplicate `visual and hydraulic redesign in Round 12` line in an in-memory probe of `README.md`; both triggered findings (`README.md:1331: 'Round 1' | Round 13 test.` and `exemption README.md: 'visual and hydraulic redesign in Round 12' matches 2 times, not once`).

For `tests/card_drift.mjs` and `tests/golden/card_claimed_drift.txt`:

- Reverting `MAX_BUFFER` in `tests/card_drift.mjs` from `64 << 20` back to `1024 * 1024` (1 MiB) failed `node tests/card_drift.mjs origin/main` with exit code 1 (`ENOBUFS`).
- Dropping one claimed state (`no_plan`) from `tests/golden/card_claimed_drift.txt` failed `node tests/card_drift.mjs origin/main` with exit code 1 (`DRIFT      no_plan (unclaimed)`).
- Adding `editor_schema` to `tests/golden/card_claimed_drift.txt` failed `node tests/card_drift.mjs origin/main` with exit code 1.

## Null control

- On unmodified `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, `processSwitchHtml` omits `.pv-beta` and `tests/doc_claims.py` flags both `Round 12` lines under `R10-USER-DOCS-FINAL` (`475/476` passed before the `STATELESS_EXEMPT` entries).
- Without `topo.plant`, `modeSwitch` is empty, so neither the switch nor `.pv-beta` renders.
- After removing the inline hex fallbacks in `.pv-beta`, `process view control (4)` and `cardStyleBlock` pass for both light and dark themes (`ALL CARD CHECKS PASSED`).
- `editor_schema` renders no card stylesheet and stays `identical` in `node tests/card_drift.mjs origin/main` (`card_drift: 49 state(s) moved and claimed, 1 identical`), and `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only` passes (`claims hygiene: origin/main ok`).

## Figures

none

## Red checks

- `tests / fast (3.14, 4/4)` (at earlier commit `95c609277fc6`, run `50868536233`, job `157011281414`): failed in `node tests/card_drift.mjs 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` because `showAt()` called `execFileSync` without raising `maxBuffer` past Node's 1 MiB default while `heatpump-optimizer-card.js` is 1,114,050 bytes, and 49 drifted `<style>` states were unclaimed in `tests/golden/card_claimed_drift.txt`. Cheaper detector: running `PYTHONPATH=tests/hastub python3 tests/plan_view.py && node tests/card_drift.mjs origin/main` locally (~6 s, already wired in `tests/run.sh`; standing cost 0 s added). Both causes are fixed at `791146bd7b0a`.
- `tests / nightly-status` (at earlier commit `95c609277fc6`, run `50868536233`, job `157010244426`): unrequired check reporting that the last concluded scheduled `nightly.yml` dispatch (`50715060230` on `924c213`) failed `mutation-ledger-plan`, `mutation-nightly`, and `nightly-ha (floor)` on `main`, outside this PR's diff (`REPORTER_INPUTS` untouched). No cheaper PR-local detector exists because `nightly-status` reads the scheduled `nightly.yml` run on `main`; `main`'s nightly lane owns the repair.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
