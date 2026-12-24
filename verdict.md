Design review: revise 8884ad75eabd9a371a5b68f94749fbcd359459f2: product-tradeoff-regression, class-open

Group R12-MOVE-M5-CARD-SPLIT. Measured on dec1f2eb21c85b3a0a2b6d2068c3b9f2385d73b4 with `proto/proto.py` parts 1234 applied (0 misses). "The card" is `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`; card lines are the base's unless marked "proto".

## The note's figures stand on that tree

| reading | note | here |
|---|---|---|
| `score.py --diff` | 99 -> 47, 67 -> 14, +1.06 | 99 -> 47, 67 -> 14, +1.0589, no other metric listed |
| `tests/card.mjs`, base and prototype | 2277 ok, exit 0 | 2277 ok, exit 0, outputs byte-identical |
| `tests/card_drift.mjs` against the base commit | 50 of 50 identical | 50 of 50 identical |
| `tests/card_browser.mjs`, prototype | 165 ok | 165 ok, exit 0 (base not run here) |
| `proto/equiv.mjs` | 1515 compared, 0 differ; perturbed 27 | the same |
| `proto/render_matrix.mjs` | 2095 cells, 769 distinct, 0 differ | the same |

Not rerun: the per-part score rows, `proto/mutants.py`, `proto/module_probe.cjs` and the matrix's `--perturb`.

## Revise points

1. **product-tradeoff-regression: P2's `onButton` opens the layout editor from buttons that did not open it.** `design.md`, "The owners", P2: `listen` binds every match. `LayoutEditor.attach` (card 21903; proto 21817) bound the first `.layout-edit-toggle` only. The lit tank buttons (`SetupPage.tankBarHtml`) and the lit plumbing buttons (`plumbingBarHtml`) carry the same class, and `attach` receives the whole dialog (card 23158). In Chromium, admin user, one click on a fresh card each:

   | button clicked, lit | base | prototype |
   |---|---|---|
   | tank, hot water | `apply_topology`, editor closed | `apply_topology`, **editor open** |
   | tank, wood | `apply_topology`, editor closed | `apply_topology`, **editor open** |
   | process view, 1st lit plumbing button | editor open (see decision A) | editor open |
   | process view, 2nd and 3rd | editor closed | **editor open** |

   Controls: "Edit layout" opens the editor in both builds; an unlit wood tank button opens it in neither. No finding names this change, and "nothing visible may change" is the note's own invariant.
   Fix wanted: state for each site moved from `querySelector` to `listen`, `onButton` or `onField` how many elements its selector can match under the root it is given, and bind `.layout-edit-toggle` so that no tank or plumbing button gains the handler. In the views probed the other moved selectors match at most one element; `.wi-auto`, `.wi-add-wood` and `.wi-quiet-frac` never rendered in the probe, and by reading the templates each is emitted at most once.
   Carry: R12-MOVE-M5-CARD-SPLIT

2. **harness: the evidence plan cannot see point 1.** Every suite and probe in the table above passes on the prototype with the regression in it. The matrix compares markup; `design.md`, "Setup matrix", hands gestures to the two suites and the pins, but `tests/card.mjs` clicks a tank button (3861) and reads only the service call, `tests/card_browser.mjs` never touches one, and the P2 pins do not name it.
   Fix wanted: a gesture check in P2's evidence that compares base and part by clicking each bound control and comparing the editor state and service calls, over the tank and plumbing rows of the D12 matrix. Its perturbation is this prototype's `onButton(root, ".layout-edit-toggle", ..)`, which must fail it.
   Carry: R12-MOVE-M5-CARD-SPLIT

3. **class-open: rules that get an owner here are still written by hand elsewhere.** `design.md`, "Copies that stay, and why", says of what is left "None is a rule with two owners". That list is the counter's output, and `shape_copies` and the clone window are a floor, never the census (`D7.md` step 8). Left in the prototype and not named in the note:
   - `canCall`: `bindAwayStrip` (card 10705) still reads `hass && typeof hass.callService === "function"`.
   - `failedCall`: `runAction` in `attachSetupAssistant` (15738) still writes `L("setup.assistant_err", { err: serviceFailureText(host.hass, err) })`, its exact body; the prototype's pattern takes `errors.*` keys only.
   - `openEdit`: `editing()` (21803) repeats its condition directly above it.
   - `readNumber`: `num` in `healthModelHtml` (15198) repeats the empty-value guard with NaN for null; it is R1 of `proto/remaining.txt`, so the sentence quoted above is wrong for it.
   - `stop`: handlers calling `ev.stopPropagation()` themselves in `bindAwayStrip`, `BoostStrip.bind` (14025), `ExpandedDialog.sync` (16091), `attachProcessSwitch` (20699), `SetupPage.attach` (21268) and `_render` (22962).
   - `listen` and `onButton`: `ViewWindow.attach` (12084), `Legend.attach` (13405), `attachAdvisorPage` (15602), `attachAdvisorInbox` (15907), `attachProcessSwitch`, and `.plumbing-save` in `SetupPage.attach`.
   - no owner at all: `(plant.templates || {}).coupling != null`, once in `processInsertManifolds` and once in `processTagRouting`.

   Fix wanted: enumerate each owner's rule by a command that searches for the rule, not the counter, then cover each site or give its reason in one line. Check a site moved to `listen` against point 1 first.
   Carry: R12-MOVE-M5-CARD-SPLIT

## Decision to route

A. **decision: orchestrator.** The base already has a narrower form of point 1: in the process view there is no "Edit layout" button, so the first match is the first lit plumbing button, and clicking it opens the layout editor. No finding names it. Either this group keeps it as it is, or a finding is opened and the group's selector fix cures it in the same pull request. This is no revise point.
   Carry: R12-MOVE-M5-CARD-SPLIT

## Checked and accepted

- Layout: ADR-R12-044 (`plan/r12` at f35866216b) says "the module layout is the designer's", so owners inside the card file are allowed. The note's reasons (unversioned sibling URL, classic-script loaders) are taken from its text and `proto/module_probe.cjs`, not rerun.
- The three input differences in "Behaviour" are accepted: each replaces a throw on an input the note says cannot reach the card.
- Seam: every owner is stateless or acts on what it is handed; no new write path into another module's state.
- Siblings: the process-flow designs are in the base; the N-zone designs assign their card work to R12-NZONE-CARD-DOCS, which follows this group. No other design ref with r12 in its name claims this seam.
- Previews: none owed; no view or diagram is new or reshaped.
- Cost: four serial pull requests of 343 lines added and 471 removed in total fit size L.

## Notes for the fixer

N1. "Evidence" gates each part on its own lower counter rows, while "Files" lowers them in P4 only and leaves `tests/ci_budgets.json` out of the edited list. Lower the rows in each part: `tests/ci_ratchet.py` refuses growth only, so P1 to P3 would otherwise leave their gain unguarded.
   Carry: R12-MOVE-M5-CARD-SPLIT

N2. `tests/card.mjs` and `tests/card_drift.mjs` need the payload `tests/plan_view.py` writes; point `HPO_PLANDATA` at one file for both trees, or each looks for its own and stops before its first check.
   Carry: R12-MOVE-M5-CARD-SPLIT

Seat token count: not reported by the harness.
