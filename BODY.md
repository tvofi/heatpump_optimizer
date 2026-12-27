**Every rule the dashboard card uses is written in one place.** R12-OWNER-CARD-MODULES, part C of the approved design (`design/r12-owner-card-modules` at `5845efefc448`, approved at `7ff69b01967e`). The card stays one source file. A service call, what is said of its outcome, and the rules of what the card reads and draws now have one owner each. `archscore.card_clone_copies` drops from `45` on `origin/main` (budget `47`) to `38`, recorded in `tests/ci_budgets.json`.

Rebased onto `origin/main` (`0e3e1740ef6ed58f5418322dc091dc8d2911876d`) from `handoff/r12-owner-card-modules` (`390da1ca9183a6c5db13dda9c4fc7b7735fc7f17`), dropping the unmerged `handoff/r12-nzone-card-docs` stack (`c530e75d38ca`) so only R12-OWNER-CARD-MODULES part C lands here. Only three files change: `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, `tests/card.mjs`, and `tests/ci_budgets.json`. No Python file, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or claimed drift file is touched.

Release note: none. No text, service call, payload, markup, style or draft rule changes.

## Head

`d4cde08a3b0efe7c071a2425cf0628ea54dd3e7d`.

## What a reviewer should see

- **Rebased cleanly onto `origin/main`, standalone without `R12-NZONE-CARD-DOCS`.** Commits `5b4a43f2a42` (calls and outcomes) and `27f6d0efeb1` (reads and drawing) are ported onto `origin/main`.
- **Conflict resolutions against `origin/main`:**
  - `scoreAttributes(plan)` stays the owner of the score sensor attributes, implemented via `statAttrs(plan, "_plan_optimization_score")`; `scoreParts`, `degreeTiles`, and `healthWaitingWhy` keep calling `scoreAttributes(plan)`.
  - `origin/main`'s `degreeTiles`, `degreeUnpriced`, and `degreeWaitRow` stay intact.
  - `fmtExpiry(when, todayKey)` keeps `origin/main`'s `todayKey` signature and delegates time formatting to `whyClock(when)`.
  - Zone-group-only helpers (`isUnheated`, `zoneFacts`, `zoneWhy`, `healthZoneRow`, `processZoneShares`) and `acab6363468` are omitted because `R12-NZONE-CARD-DOCS` is not yet on `origin/main`; `processZones` is kept (4 sites unified into 1).
  - The new meter/tile check in `tests/card.mjs` uses `tests/plant_cells.py[0].setup_topology.plant` instead of `plan.zone_groups[0].setup_topology.plant`.
- **Two orders move with no draw between**, unchanged from `390da1ca9183`: a layout save clears the edit before its status text is set, and the picker's `assign` looks the status line up after the render instead of before the call (design verdict N3).
- **Design verdict notes N1 and N2 hold on this tree:** no stale `WHY_RUNNING_KW` comment sits above `whyClock`, `windowFieldsHtml` sits above its own comment, and `isEntityId` sits cleanly before the `parseConfig` comment.

## Alternatives

- Merging `origin/main` directly into `390da1ca9183` drags 147 non-ledger files from the old `v11.0.8` `R12-NZONE-CARD-DOCS` stack and creates 18 conflicts across Python modules, `claimed_drift.txt`, `card_claimed_drift.txt`, `features_frozen_budgets.json`, and `tests/mutation_ledger/`. Dropping that unmerged stack keeps this pull request strictly scoped to the three card/budget files.
- Leaving `archscore.card_clone_copies` at `47` or `40` would leave headroom; lowering it to the measured `38` pins the improvement.
- Joining `.health-row` and `.fact-inbox-row` would change style text in all 50 states of `tests/card_drift.mjs` and is left out.

## The two numbers asked for

- By the counter (`tools/audit/archscore/metrics/card.py`): `card_clone_copies` `45 -> 38` (budget `47 -> 38`), `card_rule_copies` `12 -> 12`, `card_dead_definitions` `0 -> 0`.
- Real repetitions found and left: 1, the style rule shared by `.health-row` and `.fact-inbox-row`.

## Mutation proof

Carried from the owner-rule checks in `tests/card.mjs` (both `ruleSites` blocks run directly at `d4cde08a3b0efe7c071a2425cf0628ea54dd3e7d`, counting each rule at 1 owner site or its named exceptions; on unmodified `origin/main` those checks fail with the duplicated counts). In `390da1ca9183`'s mutation table, wrong owners tested one at a time were killed by `tests/card.mjs`:

- `storedPositions` ignores store -> FAIL `a published position moves the box it names`
- `callOwn` never asks for response -> FAIL `UX-HEALTH H: the collection status is asked of debug_collect with a response, for this entry`
- `say` drops tone -> FAIL `a refused simulation ("invalid_windows: bad") reads the en no-answer line, not the server's text`
- `gradeText` drops reason -> FAIL `and says the unmeasured part has no evidence, not zero`
- `derivedStatId` ignores older suffix -> FAIL `savings tab draws the estimated current-month row`
- `layout save` leaves editor open / closes on refusal -> FAIL editor-open / editor-stays-open checks
- `unread` ignores restored state -> FAIL `startup phase 1 (NOT_RUNNING, both restored)`
- `clampNum` has no upper end -> FAIL `a very wide dialog does not turn the legend into a headline`
- `isDrawn` ignores legend -> FAIL `toggling a series changes the chart`
- `touches` counts meeting ends -> FAIL `a crowded lane draws one shared target carrying its members`
- `hitSize` never grows -> FAIL `a pipe in the layout editor takes the pointer across 24 px at 375 px`
- `_shareLeft` reversed -> FAIL `boost: the bar starts at the share left`
- `isEntityId` takes any text -> FAIL `process card: each of its options is refused with the main card's words when malformed`

Individual owner mutants were not re-run separately on this Mac rebase; the `ruleSites` blocks and full `tests/card.mjs` suite were run directly at `d4cde08a3b0efe7c071a2425cf0628ea54dd3e7d`.

## Null control

- `node tests/card_drift.mjs origin/main`: `card_drift: identical in all 50 states` (card file byte-identical to `d4cde08a3b0efe7c071a2425cf0628ea54dd3e7d`).
- `tools/audit/archscore/metrics/card.py` on `origin/main`: `card_dead_definitions=0 card_clone_copies=45 card_rule_copies=12`.
- `tools/audit/archscore/metrics/card.py` at `d4cde08a3b0efe7c071a2425cf0628ea54dd3e7d`: `card_dead_definitions=0 card_clone_copies=38 card_rule_copies=12`.

## Figures

- `python3 tools/audit/archscore/metrics/card.py`: `card_clone_copies` 45 -> 38 (budget 47 -> 38 in `tests/ci_budgets.json`), `card_rule_copies` 12 -> 12, `card_dead_definitions` 0 -> 0.
- `node tests/card_drift.mjs origin/main`: identical in all 50 states.
- `node tests/card.mjs`: `ALL CARD CHECKS PASSED` (2435 `ok` lines, exit 0).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (115 counting rules hold, all budgeted rows ok).
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `python3 tests/comment_ratchet.py`: `RESULT base=9b4f4fb45d4d files=262 long_units_base=1914 long_units_head=1914`, `comment_ratchet: OK`.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 0e3e1740ef6e (a data-file read is not seen)`.
- Not run on this Mac (kept light; CI covers): `tests/card_browser.mjs`, `tests/features_plan.py`, `tests/replay.py`, `tests/entities.py`, `tools/audit/archscore/gate.py`, and `tests/mutation_table.py`.

## Red checks

- `code-scanning alert 89 (py/redos)` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES = re.compile(r"(?:^|[;&|(]\s*)git\s+(?:-[Cc]\s+\S+\s+)*(?:checkout|restore)\s")`): pre-existing on `origin/main` (last modified in `e1d4ff6046b`), untouched by this branch. Cheaper detector: none outside CodeQL; no regex-complexity linter currently runs in `tools/` over `dev/audit/harnesses/` (standing cost: running CodeQL's `py/redos` query on harness regexes, or rewriting `_GIT_RESTORES` without nested/repeated whitespace groups in a separate harness pull request).
- `code-scanning alert 90 (py/redos)` at `dev/audit/harnesses/mutant_guard.py:193` (same `_GIT_RESTORES` pattern): pre-existing on `origin/main` (last modified in `e1d4ff6046b`), untouched by this branch. Cheaper detector: none outside CodeQL; no regex-complexity linter currently runs in `tools/` over `dev/audit/harnesses/` (same standing cost as alert 89; separate harness pull request owns any fix).

## Forward-carry

- `.health-row` and `.fact-inbox-row` share one style rule, left for the next change to the stylesheet. `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` Carry: dismissed: the design leaves it to whichever change next moves the stylesheet, and no such group is planned

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
