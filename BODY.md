The owner's ruling of 2026-12-02 (tvofi) reverts the 2026-11-04 rule. Firewood's cost is now subtracted from the saving: the planned saving subtracts the horizon's forecast wood heat, and the monthly saving subtracts each settled interval's detector wood heat. Both are priced at the configured firewood price per kWh of useful heat, labelled `estimated`, and that label replaces the old "firewood's cost is not counted" note.

This head builds the approved design (design/r11-owner-wood-cost-saving c7ec348cd43c; its review, design-verdict d066bf9f06, approves it) as one part. It takes the **third case of the design's section 7**, under the orchestrator's ruling of 2026-12-03T10:24Z: the per-source fuel interface is built now with wood as its first supplier, and R11-OUTSIDE-HYBRID-SOURCE part 4 plugs in later.

The interface has three faces:
- **Planned:** `optimizer._planned_fuel_sek` takes a `heat_kw` per supplier. It feeds `OptimizationResult`'s per-source fuel and is subtracted at both saving sites. It never enters the objective or `predicted_cost`.
- **Realised:** the pending snapshot carries `fuel` as `{source: [kW, cost]}` (`wood_fuel.wood_settlement`, one detector read). The ledger books it as `FUEL_LINE_PREFIX` lines and per-source `UNPRICED_META_SUFFIX` hours.
- **Refill:** wood declares no refill cap (design section 4).

This seat resumed the prior dispatch's step chain at afd3f4ff7e, fast-forward only, and added the commits after it:
- **Verdict note w9:** the price also requires the external-heat detector to be on. With the detector off, every interval books as unpriced and the row reads `not_counted`.
- **Months booked before the fuel line existed** (no `FUEL_BASIS_META`): on a wood house these state no saving, where they read `estimated` with no firewood charged at afd3f4ff7e.
- **Three old wood-calibration checks** in `tests/features.py` now carry a wood snapshot, at the frozen line count. One of them now expects the pre-line month to state no saving.
- **The surface seam** pins the w9 term with a coil house and adds the wood floor's M1 grid.
- **`class_excess_loc` re-recorded** 17086 -> 17092.

The brief's carries:
- **Carry 0** (r11-seam-solver-coopt, item 1dbaf4b7): a term added to the published objective outside `objective` would rank the descent arms on one value and publish another. Re-measured at the merge base 69c36b44489d:
  - `arm_through` and `_lowest_arm` are absent there (`grep -rn "arm_through\|_lowest_arm" custom_components/` prints nothing), because that group is unmerged.
  - The firewood fuel enters no objective at all. It is subtracted from `predicted_savings` after the solve.
  - features_plan's "a priced wood forecast lowers the planned saving by price x forecast wood kWh, and the plan, its cost and its objective are the unpriced plan's" shows the published objective equal, bit for bit, with and without a price.
- **Carry 1** (the approved design and the orchestrator's 2026-12-03T10:24Z ruling): built as one part, the third case of the design's section 7, as stated above.

**Round 2 repair** of the blocked verdict at 7c412fc19c87 (origin/verdict/4067, f2b1a8d80bdd). Four commits on 7c412fc19c87, no merge:
- **The month's label is its row's.** `notifier._monthly_receipt` now reads the month row's `saving_wood_cost` (`ledger.MonthlyLedger._fuel_columns`), not `wood_fuel.saving_wood_cost(data)`, the price in force when it fires. The card's `woodNoteKey` takes the row: the receipt reads the receipt month's row and, where that row withholds its saving as `not_counted`, states `savings.wood_note` in place of the saving, as the meter-floor note does. Each table row with `not_counted` carries a new badge `savings.wood_not_counted` (en, sv, de). The table's page notes are one per label the rows carry, not one from the sensor. `MonthlySavingsSensor.extra_state_attributes` keeps the payload predicate, which the verdict allows: it labels the sensor's state, not a month row, and the card no longer reads it.
- **`docs/automations.md`** lists the two new reasons why `saving_sek` is `null`: hours wood heated without a firewood cost estimate, and a wood house's month booked before firewood's cost was counted. `saving_wood_cost` is described as the month's own label. `docs/dashboard-card.md` states the badge and that each month's note follows its own row.
- **The three surviving mutants have killing checks** in `tests/features_surface.py`: the open month's fuel is scaled by `coverage_factor` (m2), a month whose wood was configured after its first booking stamps no fuel basis (m4), and the firewood price needs the tank-top probe on a house that has only the bottom probe (m11). A house with no probe at all is refused earlier by `wood_fuel_ready`, which takes either probe, so m11 survived the first form of this check.

Alternatives considered for the label:
- Re-deriving the label in each surface from the row's `savings_sek` and `fuel_sek`. Rejected: that duplicates the ledger's rule, and a priced month with no fire has no `fuel_sek` but is still `estimated`.
- Stamping the label from the payload when the receipt is built. Rejected: that is the defect.

**Round 3 repair** of a CI red at 58280d6eadec, not a review block: `tests / browser` (job 145687930620) failed two checks that passed at 7c412fc19c87. Round 2's c5652137bbae and 2b350613721b keyed the card's `woodNoteKey`, the table's page notes and the new row badge on each month row's `saving_wood_cost`, but `tests/card_browser.mjs` still gave its savings rows no such key. The production keying stays; the fixtures now carry the labels the ledger writes:
- **`savingsRows`** (the phone-width disclaimer check): with wood configured, the old-basis month carries `not_counted` (it predates its fuel line, so `ledger.MonthlyLedger._fuel_columns` withholds it) and the priced month `estimated`; without wood neither carries the key, as the ledger writes none. The check now reads every `.savings-wood-note`: both notes, `estimated` first, each painted within 320.5 px. A new check, "and only the month its row withholds wood's cost for is badged so", reads the `.savings-wood` badge on the withheld row and not on the priced one. The no-wood check also requires no badge.
- **The P9 grid's `savings_page_wood` state**: its old-basis row carries `not_counted`, and a priced row carrying `estimated` is added, so the grid renders both notes and measures their contrast and overlap.

This round also merges origin/main 96ddd13eff26 (the v10.2.1 stamp), because `git merge-tree --write-tree origin/main 58280d6eadec` reported a conflict in `tests/golden/claimed_drift.txt`. The stamp emptied the list under `claims-for: 10.2.1`. The merge keeps only this diff's `coord_all_features` line and drops the four `R11-SEAM-combi-split` lines the stamp expired. Nothing else conflicted.

### D12 combination matrix

The axes the diff reaches are the secondary heat source (wood), its probes and detector, the wood-to-hot-water coil, and DHW. No firewood cost enters the solve's objective or any actuator write (features_plan, "the firewood price moves no plan"). So the control surface, the buffer and mixing-valve setpoints, the emitters, the zones and cooling are reached only through the plan, and each of those plans is unchanged bit for bit. Each row below names the check that drives it.

| row | setup | behaviour | check |
|---|---|---|---|
| 1 | no wood (null) | rows bit for bit: no fuel line, no `fuel_sek`, no `saving_wood_cost`; no price key; no card note or badge | features_surface "a house without wood keeps its rows bit for bit…", "a house without wood publishes no firewood price key…"; card.mjs "no wood note and no wood badge without wood"; card_browser "a house with no wood configured carries none" |
| 2 | wood, price, top probe, detector on, fire | saving reduced by the wood line, `estimated` | features_surface "a wood month's saving is reduced by its wood line…"; card.mjs "a wood month with an estimated cost says…" |
| 3 | wood, price, detector on, no fire | saving stands, `estimated` | features_surface "wood with a price, a coil and the detector off is never estimated… with the detector on and no fire the saving stands, estimated" |
| 4 | wood, no price | every heated interval unpriced, no saving stated, `not_counted`, badge | features_surface "a month wood heated without an estimate states no saving…"; card.mjs "a wood month whose firewood cost is not counted…"; card_browser badge check |
| 5 | wood, price, bottom probe only (no top probe) | no price in force | features_surface "the firewood price needs the wood-tank top probe…" |
| 6 | wood, price, no valve outlet probe | interval unpriced | features_surface "the settlement snapshot books… unpriced without the price or the valve outlet probe…" |
| 7 | wood, price, coil, detector off | never estimated | features_surface "wood with a price, a coil and the detector off is never estimated…" |
| 8 | wood, month booked before the fuel line, or wood configured mid-month | no saving, `not_counted` | features_surface "a wood house's month booked before the fuel line…", "a month whose wood was configured after its first booking…" |
| 9 | wood, DHW present (joint solve) and absent (space-only) | priced fire lowers the planned saving by price × kWh; plan and objective unchanged | features_plan "hot-water joint solve: …" and "space-only solve: …" arms |
| 10 | open (partial) month | fuel scaled by coverage factor | features_surface "the open month's fuel is scaled by its coverage factor…" |

The null control is row 1 and the goldens: `env_drift.py --all 96ddd13eff26` printed `NO UNCLAIMED DRIFT: 56 scenario(s)`. The only claimed fixture is `coord_all_features`, the one coordinator fixture that configures wood.

## Head

4b85afecc9483b0324be2fdaed4cb9ece53fc150. It merges origin/main 96ddd13eff26 into 8ecf274f43cb, the fixture repair, whose parent is 58280d6eadec, the frozen PR head. Merge base with origin/main: 96ddd13eff26. origin/main was at 96ddd13eff26 on 2026-12-05T15:21Z. The checks under this round's `## Figures` were taken at 4b85afecc948, except where a line names 8ecf274f43cb.

Round 2 head:
2b350613721ba71c4871f05517861bcc000c848c. Its parent chain: 2b350613721b <- f0279f4666e1 <- 214fcee22cc3 <- c5652137bbae <- 7c412fc19c87, the frozen PR head. f0279f4666e1 splits a test comment that `tests/doc_claims.py`'s comment ratchet refused at 214fcee22cc3 (`REFUSE tests/features_surface.py: long units 0 -> 1`). 2b350613721b states the badge and the per-row note in `docs/dashboard-card.md`. `git diff --stat 214fcee22cc3 2b350613721b` printed `2 files changed, 7 insertions(+), 5 deletions(-)`: a comment and a doc, no code, so figures stated at 214fcee22cc3 hold for the head. Merge base with origin/main: 37086c73d85b. origin/main was at 2d6151ee6755 on 2026-12-05T11:21Z. `git merge-tree --write-tree origin/main HEAD` exited 0 (no conflict), so this round does not merge main.

Prior rounds' history:
efbd2d06d1e234aece11c8f24e80c2d9b839a9df. It merges origin/main 37086c73d85b (the v10.2.0 stamp d0f1058f4f and #4013) into the PR's previous head 9822eebb8858. Merge base and origin/main are both 37086c73d85b.

The merge had two conflicts, resolved by hand:
- `tests/golden/claimed_drift.txt`: the claim set is restated under `claims-for: 10.2.0`. It keeps only this diff's `coord_all_features` claim. Main's `config_flow` claim belongs to #4013's diff and is already in the base.
- `tests/entities.py`: the `_egb3_resolve` table is the union of both sides. It keeps the branch's `wood_fuel_price(ctx._config)` row and main's `cop_law.basis_view(...)` row (#4002). The merged file has no conflict markers and parses.

Nothing else in the code changed over 9822eebb8858. The structure deltas against the new base are the same as before: +45, +1 and +38.

Earlier head history: b13c6c2b1d14 builds on this pass's 2b2dad0cbd. It merges mutation-autofix's pin commit 72fcdd6784 and origin/main, and re-records the budgets.
Its tree equals this seat's own merge 969b47d9c6d9 except `tests/structure_budgets.json`'s `recorded_at` line: `git diff --stat 969b47d9c6d9 b13c6c2b1d14` printed `1 file changed, 1 insertion(+), 1 deletion(-)`.
The figures below were taken at 969b47d9c6d9. `python3 tests/structure.py` re-run at b13c6c2b1d14 printed the same three rows.

This repair pass adds four commits and the merge on top of 1770cd9de831:
- **The comment ratchet's long unit is split.** The wood floor's comment in `tests/features_surface.py` is now four sentences, each under 40 words.
- **Ledger coercion.** The ledger's grid fee and fuel-entry checks now read `const.finite_float`, the coercion `ledger.py` already imports. Its local copy `_finite` is deleted. `class_excess_loc` is re-recorded 17092 -> 17091.
- **Stale pin dropped.** The fee line's main-side BOOLOP pin (`observe_spot_and_settle_savings.BOOLOP.81ee8fec`) named a site the inventory no longer generates, so it is removed.
- **Mutation pins.** The diff's 21 mutation sites are pinned, with three new checks for the sites that survived.

## Mutation proof

**Round 3** (hand mutants: each one textual edit to a `git archive` copy of 8ecf274f43cb, which has `tests/plan_view.py` run first, then `HPO_BROWSER_SCOPE=full node tests/card_browser.mjs`; harness `mutants.sh` in the seat's scratch):
- **The fix reverted** is 58280d6eadec itself, where the browser lane printed `2 BROWSER CHECK(S) FAILED`: the disclaimer check (`["",0]`) and the P9 colour check (`1 unreached: .savings-wood-note`).
- `M1_rows_drop_cost` (`savingsRows`' rows carry no `saving_wood_cost`): rc=1, 2 FAIL. The disclaimer check failed (`[[],0]`), and so did the badge check (`[false,false]`).
- `M3_grid_drop_both` (the grid's two rows carry no `saving_wood_cost`): rc=1, 1 FAIL, P9 `1 unreached: .savings-wood-note`.
- `M2_grid_drop_cost` (only the grid's `not_counted` row loses its key): rc=0, not a kill. The `estimated` row still renders a `.savings-wood-note`, so the colour rule stays reached. The rule is measured if either label is present, and M3 removes both.
- `M4_badge_off` (production: the card's `tr()` sets `const unpriced = false`): rc=1, 1 FAIL, the badge check (`[false,false]`).
- `NULL` (a comment's spacing): rc=0, `ALL BROWSER CHECKS PASSED`.

**Round 2:**
Spec mutants (each one textual edit, cmd as named; NULL first, `SURVIVED NULL` in each run), measured at c5652137bbae, m11 again at 214fcee22cc3:
- `python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd "bash -c 'PYTHONPATH=tests/hastub python3 tests/features_surface.py'"`:
  - `KILLED r1_receipt_label_from_payload`: the receipt's `(saving or {}).get("saving_wood_cost")` goes back to `wood_fuel.saving_wood_cost(data)`.
  - `KILLED m2_fuel_unscaled_by_factor`, `KILLED m4_basis_stamp_every_booking`: the reviewer's own mutants, unchanged from `ev/mutants_spec.json`.
  - `KILLED m11_price_needs_no_tank_probe`. At c5652137bbae it printed `SURVIVED`, because that check's house had no probe at all. It was re-run at 214fcee22cc3.
- `--cmd "bash -c 'PYTHONPATH=tests/hastub python3 tests/plan_view.py >/dev/null && node tests/card.mjs'"`:
  - `KILLED c1_receipt_label_from_sensor`: the receipt's `woodNoteKey(row)` reads the sensor's attribute.
  - `KILLED c2_no_withheld_badge`: the row badge's predicate becomes `false`.
  - `KILLED c3_no_withheld_receipt_note`: the withheld month's receipt note becomes `false`.
  - `KILLED c4_table_note_from_one_label`: the table notes read the `estimated` label only.
- `mutant_run.py --list --diff 7c412fc19c87...HEAD` draws `notifier.py:40 LINE_REVERT` (the import line) and `notifier.py:103 STMT_DEL`. Neither is the fix's edit: the receipt's expression spans two lines, so it is HAND-OWED and mutated by hand as r1 above. The card is outside the drawn `.py` set and is mutated by c1-c4.
- Failing test first: with 7c412fc19c87's `notifier.py` restored, `features_surface.py` printed `1 of 523 FEATURE CHECKS (surface) FAILED`, on the receipt-label check. With its card restored, `card.mjs` printed `2 CARD CHECK(S) FAILED`, the two row-label checks.

**Prior rounds:**
`python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd "bash -c 'PYTHONPATH=tests/hastub python3 tests/features_surface.py && PYTHONPATH=tests/hastub python3 tests/features_plan.py'"` runs the NULL mutant first; it printed `SURVIVED NULL`. Each spec mutant below replaces one production line or expression of the fix, and each was measured at 89ea39b7f1e0:
- `KILLED planned_product`: `_planned_fuel_sek`'s product becomes 0.0.
- `KILLED snapshot_wood_kw`: `wood_settlement` books 0.0 kW.
- `KILLED ledger_wood_booking`: `_book_fuel`'s `self.add` is removed.
- `KILLED saving_wood_cost_branch`: `saving_wood_cost` always returns `"estimated"`.
- `KILLED w9_detector_off_books_unpriced`: `if not heating and _detecting(config)` becomes `if not heating`.
- `KILLED pre_line_month_withheld`: the `wood_configured and FUEL_BASIS_META not in meta` clause is removed.
- `KILLED pre_line_basis_stamp`: the `FUEL_BASIS_META` stamp never fires.
- `KILLED floor_max` (cmd features_surface alone): `max(1.0, measured)` becomes `measured`.
- `KILLED w9_price_needs_detector` (cmd features_surface alone): `and _detecting(config)` is dropped from `wood_fuel_sek_per_kwh`.

At this head, `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 4 --scripts tests/features_surface.py,tests/features_plan.py,tests/guard_pins.py,tests/typing_ruler.py,tests/manual_plan.py,tests/plan_view.py,tests/wood_advisor.py` drove the 21 diff-added sites. Its null control `ledger.py:40 NULL_COMMENT` survived every driver in play. It printed `PIN KILLED: 18 pinned, 3 left unpinned`, and each pin is a `tests/mutation_ledger/killed_by/` record in this diff.

Three sites survived, and each now has a killing check in `tests/features_surface.py`:
- `ledger.py:221 CMP_BOUND`: "savings_pct omits the figure at a baseline of exactly 0.01 SEK and states it just above".
- `ledger.py:452 BOOLOP`: "a fuel entry with only one of kW and price finite books no fuel line, only unpriced hours". Under `or`, the entry `[2.0, None]` reaches `kw_th * dt * cost` and raises.
- `wood_fuel.py:661 GUARD_OFF`: "a house without wood publishes no firewood price key, and a wood house publishes it". The check asserts its precondition, `not wood_furnace_on({})`.

The same command, re-run with `--scripts tests/features_surface.py,tests/typing_ruler.py,tests/guard_pins.py`, printed `PIN KILLED: 3 pinned, 0 left unpinned`, each `killed by tests/features_surface.py`.

The driver set is narrowed because the default set did not finish here. It ran 2 h, the background cap, and was stopped with no verdict, because its baselines alone took `tests/features.py` 1033 s and `tests/entities.py` 918 s on this 4-core host. A kill by any recorded driver is a valid pin. No survivor is left to the slower drivers.

## Unpinned sites
none: the pin run above printed `0 left unpinned` against the ratchet base 180261f94a32, at `1053 unpinned site(s) of 8760 candidate sites, 1050 at the ratchet base` before its last drive. The 1050 base sites are not this diff's. This round adds no drawn `.py` site beyond the two `--list` names above: `notifier.py:40` is an import, and `notifier.py:103` is not this diff's line.

## Null control

- **Round 3:** with wood absent, the `savingsRows` fixture writes no `saving_wood_cost` and the page shows no note and no badge ("a house with no wood configured carries none"). The `NULL` mutant passes the whole lane.

**Round 2:**
- **The reviewer's probe**, at both ends: `ev/probe_row_vs_payload_label.py` (sha1 46f5754cc122816f3de0813f06edd9bd73ba1245, from origin/verdict/4067), run with `PYTHONPATH=tests/hastub:custom_components:tests`:
  - At 7c412fc19c87 (git archive): `RESULT A ... receipt with price in force: {'saving_sek': None, 'saving_wood_cost': 'estimated'}` against a row reading `not_counted`, and `RESULT B ... receipt with price gone: {'saving_sek': -80.0, 'saving_wood_cost': 'not_counted'}` against a row reading `estimated`.
  - At 214fcee22cc3: A's receipt reads `not_counted` and B's `estimated`, each equal to its row.
  - Null at both ends: `RESULT null A: ... 'not_counted'`, `null B: ... 'estimated'`, the same rows read while the payload agrees.
- **features_surface's receipt check** reads each of three rows (priced, pre-line, no wood) under a price in force, a price gone and no wood: the label is the row's under all three, and absent without wood.
- **The card checks** set the sensor's attribute to the label opposite the row's, so a note that followed the sensor would fail. The no-wood page shows no wood note and no badge.
- **entities.py's `_sav_wood`** adds the two disagreeing cases: price gone with the row `estimated`, and price in force with the row `not_counted`. The sensor follows the price and the event follows the row.

**Prior rounds:**
- **A house without wood keeps today's saving bit for bit.** features_surface's no-wood month (`wood_heated` None) gains no fuel line, no fuel meta and no `saving_wood_cost`/`fuel_sek` key. Its saving equals the unchanged arithmetic.
- **The no-wood `coord_*` goldens are byte-identical**; `tests/env_drift.py --all 69c36b44489d` printed only the claimed `coord_all_features` move.
- **The unpriced or unforeseen plan:** features_plan's no-forecast and all-zero-forecast solves at a price have empty fuel and a saving equal to the unpriced solve's. The priced solve's schedules, `predicted_cost` and objective equal the unpriced one's.
- **The detector-on null of w9:** the same house detecting, with no fire, states its saving as `estimated`.
- **The pre-line null:** the same month on a house without wood keeps its saving and gains no wood key.

## Figures

Round 3, at 4b85afecc948 (each Python script with `PYTHONPATH=tests/hastub`):
- **Scope of this round's own delta:** `python3 tests/closure.py select --diff 58280d6eadec --workdir <dir>` at 8ecf274f43cb printed `MODE: SCOPED -- 1 script(s) run, 39 scoped out`. Its `scope.run` names `tests/doc_claims.py`, which printed `ALL 449 checks PASSED`. Against the PR's merge base, `--diff 7eec6bb935f0` printed `MODE: SCOPED -- 35 script(s) run, 5 scoped out` at 8ecf274f43cb.
- **Browser lane** (`NODE_PATH=/opt/node22/lib/node_modules PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers HPO_BROWSER_SCOPE=full node tests/card_browser.mjs`, after `tests/plan_view.py`): `2 BROWSER CHECK(S) FAILED` at 58280d6eadec, and `ALL BROWSER CHECKS PASSED` at both 8ecf274f43cb and 4b85afecc948.
- `node tests/card.mjs`: `ALL CARD CHECKS PASSED`.
- `tests/golden.py`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 56 committed fixture(s)`.
- `GOLDEN_MODE=drift python3 tests/env_drift.py --all 96ddd13eff26`: `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE`.
- `tests/entities.py`: `ALL 2896 ENTITY CHECKS PASSED`. This includes the check that `claims-for` equals `VERSION` 10.2.1.
- `tests/features_surface.py`: `ALL 523 FEATURE CHECKS (surface) PASSED`.
- `tests/doc_claims.py`: `ALL 449 checks PASSED`.
- `tests/structure.py`: `STRUCTURE RATCHET PASSED`, with `class_excess_loc=17040`, `max_class_loc=7628` and `module_excess_loc=21709`. Main's budgets at 96ddd13eff26 are 16995, 7627 and 21671, so the deltas are +45, +1 and +38, as in round 2 (`## Raise justification`).
- **Architecture score:** `python3 tools/audit/archscore/score.py --diff 58280d6eadec HEAD` printed `Architecture score: dS +0.0000 NULL`.
- **Harness:** `dev/audit/harnesses/r11_owner_wood_cost_saving.py` measures the fuel path, and this round changes no production line, so it was not re-run. The companion that reads this round's defect is the browser lane at 58280d6eadec and at the head.
- **Seams of the class:** `grep -n "saving_wood_cost" tests/card_browser.mjs` returns each browser-lane fixture of a labelled row: `savingsRows` and `savings_page_wood`, both closed in this diff. The P9 grid's other savings states (`savings_page`, `savings_page_floor`, `savings_open`) are no-wood houses and rightly carry no key.

**Round 2,** at 214fcee22cc3:
- **Scoped gate:** `python3 tests/closure.py select --diff 37086c73d85b --workdir <dir>` printed `MODE: SCOPED -- 34 script(s) run, 5 scoped out`. This round ran the scripts its delta reaches (notifier, card, docs, three test files): each with `PYTHONPATH=tests/hastub`, at 214fcee22cc3 unless named:
  - `tests/entities.py`: `ALL 2896 ENTITY CHECKS PASSED`.
  - `tests/golden.py`: `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`.
  - `GOLDEN_MODE=drift tests/env_drift.py --all 37086c73d85b`: `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE`. The claim files are untouched by this round.
  - `tests/doc_claims.py`: `1 of 449 checks FAILED` at 214fcee22cc3, the comment ratchet on this round's new test comment. At f0279f4666e1 and at 2b350613721b it printed `ALL 449 checks PASSED`.
  - `tests/structure.py`: `STRUCTURE RATCHET PASSED`.
  - `tests/debug_collect.py`: `ALL 194 DEBUG COLLECT CHECKS PASSED`.
  - `tests/validate.py`: `NO ISSUES`.
  - `tests/typing_ruler.py`: `ALL 12 typing-ruler source checks PASSED`.
  - `tests/guard_pins.py`: `ALL 444 GUARD PIN CHECKS PASSED`.
  - `tests/finite_boundary.py`: `ALL 127 FINITE BOUNDARY CHECKS PASSED`.
  - `tests/deployment_shape.py`: `ALL DEPLOYMENT SHAPE CHECKS PASSED`.
  - `tests/edge.py`: `ALL EDGE CASES PASS`.
  - `tests/harness_headers.py`: `ALL 112 HARNESS HEADER CHECKS PASSED`.
  - `tests/md_tables.mjs`, at 2b350613721b: `RESULT doc_misrendered_lines=0`.
  - `tests/card_drift.mjs`: `card_drift: identical in all 50 states`.
  - `tests/features.py`, at f0279f4666e1: `ALL 6461 FEATURE CHECKS PASSED`.
  - The other `scope.run` scripts were not run locally this round and are left to CI. This round changes production code only in the receipt event's `saving_wood_cost` and the card's savings page.
- **Seam script:** `PYTHONPATH=tests/hastub python3 tests/features_surface.py` printed `ALL 523 FEATURE CHECKS (surface) PASSED` at f0279f4666e1 (no code moved after it): 520 plus the m2, m4 and m11 checks. The receipt check is rewritten in place.
- **Card:** `node tests/card.mjs`, after `tests/plan_view.py`, printed `ALL CARD CHECKS PASSED`.
- **Kernels:** `bash tools/audit/seat/cloud-setup.sh --kernels bash -c 'PYTHONPATH=tests/hastub python3 tests/features_surface.py'` at 214fcee22cc3 printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- **Harness:** `dev/audit/harnesses/r11_owner_wood_cost_saving.py` (sha1 2a1df62eb512daddf6b4aba13c55955228c9b642, unchanged) measures the fuel path, which this round leaves alone. It printed 40 `RESULT` lines at 214fcee22cc3 and at 7c412fc19c87, and `diff` of the two printed nothing (`HARNESS_RESULTS_IDENTICAL`). The companion that reads this round's defect is the reviewer's probe under `## Null control`.
- **Seams of the class:** `grep -rn "saving_wood_cost" custom_components/ blueprints/` (excluding `__pycache__`) returns each reader of the label. Each one's disposition:
  - `ledger.py` `_fuel_columns`: the source.
  - `notifier.py` `_monthly_receipt`: closed in this diff, reads the row.
  - card `woodNoteKey`, the receipt, and the table's badge and notes: closed in this diff, read the row.
  - `sensor.py` `MonthlySavingsSensor.extra_state_attributes`: kept on the payload. It labels the sensor's state, not a month, which the verdict allows.
  - `wood_fuel.py` `saving_wood_cost`: the payload predicate the sensor reads.
  - `payload.py`: the typed key.
  - `blueprints/automation/notifications.yaml`: reads the event, so it follows the row through the notifier.
- **prepr:** `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body>` (scoped, fixer.md step 5) printed `PRE-PR: 2b350613721ba71c4871f05517861bcc000c848c ... rc=0`. Its `diff mutants` step was skipped (`MUTANT_CMD unset`). The diff's only drawn `.py` sites are the two `--list` names under `## Mutation proof`, and the fix's own lines are mutated there by spec. Its `unpinned sites` step printed `the diff adds no unpinned mutation site`.
- **Structure:** `python3 tests/structure.py` printed `class_excess_loc=17056`, `max_class_loc=7628` and `module_excess_loc=21714`, the same as at 7c412fc19c87, and `STRUCTURE RATCHET PASSED`.
- **Architecture score:** `python3 tools/audit/archscore/score.py --diff 7c412fc19c87 HEAD` printed `Architecture score: dS +0.0000 NULL`.

**Prior rounds:**
- **Scoped gate:** `python3 tests/closure.py select --diff 6c57eb2ee620db3000a8732ba3af5a8645a89745 --workdir <dir>` printed `MODE: SCOPED -- 33 script(s) run, 5 scoped out`.
  - Every `scope.run` script ran at this head with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift GOLDEN_REF=6c57eb2ee620`, and all 33 exited 0. `tests/features.py` printed `ALL 6461 FEATURE CHECKS PASSED`.
  - `tests/stress.py` ran alone after the other 32, which ran four at a time, and printed `ALL 122 STRESS CHECKS PASSED`.
  - Before the merge, at 2b2dad0cbd, `stress.py` had run inside the parallel batch and exited 1 on two CPU-ratio checks: "its report costs less than one reference solve" (76.2 ms vs 34.1 ms) and the sweep's 53.79x against its 52.44x budget. Run alone on the idle host it passed, because `stress.py` times its ruler on the same cores the batch shared.
- **Comment ratchet:** `python3 tests/doc_claims.py` printed `ALL 449 checks PASSED`. At 1770cd9de831 it printed `1 of 449 checks FAILED` (`REFUSE tests/features_surface.py: long units 0 -> 1`), its null control.
- **Seam script:** `PYTHONPATH=tests/hastub python3 tests/features_surface.py` printed `ALL 520 FEATURE CHECKS (surface) PASSED`. That is 517 plus the three survivor checks.
- **Harness:** `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_owner_wood_cost_saving.py` (sha1 2a1df62eb512daddf6b4aba13c55955228c9b642) exited 0 at this head. Its RESULT lines, compared with `diff` against the run at 2b2dad0cbd, are identical, and match 89ea39b7f1e0's:
  - `plan space.drop: ok drop 3.552632 price*kWh 3.552632 (kWh 9.000, price 0.394737)` and `space.doubled: ok drop x2 7.105263 vs 2x 7.105263`.
  - `space.plan_unmoved: ok objective 15.756973297359364 vs 15.756973297359364`, and the same four on the DHW path.
  - `ledger wood_line: ok line {'kwh': 18.75, 'sek': 7.401315789473684}`.
  - `design_condition_counterexample b=0.8 u=0.2 o=0.2: floor 24.00 uncal 24.00 raw 0.00`.
  - At the merge base the harness exits 1 (`AttributeError: ... 'wood_fuel_sek_per_kwh'`), because the base has no fuel path.
- **Structure:** `python3 tests/structure.py` at this head printed `class_excess_loc=17090`, `max_class_loc=7631` and `module_excess_loc=21835`.
- **Architecture score:** `python3 tools/audit/archscore/score.py --diff 6c57eb2ee620db3000a8732ba3af5a8645a89745` printed `Architecture score: dS +0.0000 NULL`. `score.py --diff 1770cd9de831f8ee5cf8cacbeca54eff604fb184 HEAD` (this pass alone) printed `dS +0.0000 NULL`.
- **Replay:** `tests/replay.py --fixture <tree>/tests/replay/synthetic-dhw-only.json` ran on one host, alternating base, head, base, head, with nothing else running. Base is `git archive 180261f94a32`, head this tree.

  | run | ruler | cpu_ratio | budget |
  |---|---|---|---|
  | base 1 | ref28 | 2.518 | 2.022 |
  | head 1 | ref31 | 2.687 | 2.084 |
  | base 2 | ref31 | 2.256 | 2.084 |
  | head 2 | ref28 | 2.396 | 2.022 |

  All four runs print `FAIL synthetic-dhw-only.json: cycle_cost`, and each also has `loop_cpu_ratio` over 0.1527.
- `python3 tools/audit/seat/merge_train.py owed-reds` printed the owed set used under `## Red checks`.

## Red checks
- `tests / browser`, at 58280d6eadec: the two fixture checks above, fixed in this round. A cheaper detector already exists: `fixer.md` step 5 runs `tests/card_browser.mjs` locally on a `GRID_SURFACE` diff, at about 5 min on this host. Round 2 changed the card and ran `tests/card.mjs`, but not the browser lane. Process state (b): the step existed and was not followed. No new countermeasure: a prepr step would add about 5 min to every card pull request to catch what the contract already requires.
- `tests / fast (3.14, 2/4)`: `tests/doc_claims.py`'s comment ratchet refused one long unit in `tests/features_surface.py`. Fixed in this pass: the comment is split, and the script prints `ALL 449 checks PASSED`. The cheaper detector already exists and costs 40 s locally: `tests/doc_claims.py` is in this diff's `scope.run`. Process state (b): the comment landed in efe88ff059, after the last scoped gate run that included `doc_claims.py`, and no later run re-executed it. No new countermeasure: the fixer contract already requires the scoped gate on the handoff head.
- `tests / mutation`: CI refused 22 diff-added unpinned sites (`MUTATION TABLE REFUSED -- 1072 unpinned site(s) against 1050`). Fixed in this pass: 21 sites remain after the fee line's change, and all 21 are pinned (`## Mutation proof`). The cheaper detector already exists: `mutation_table.py --pin-killed`, which `fixer.md` step 2 owes before the handoff. Its seam-driver run cost 15 min on this host. Process state (b): the prior pass left the sites to the CI lane. No new countermeasure: the contract already names this step.
- `budget-raise-gate / budget-raise-gate`: red by design until a decisive review at the head. The approval is the check, so no cheaper detector exists. The remaining raises and every payment tried are under `## Raise justification`. The `max_class_loc` raise has no payment that improves the architecture, which is recorded there too.
- `tests / replay`: this diff does not cause it. The merge base fails the same fixture on the same host (cpu_ratio 2.518 and 2.256 against their budgets; `## Figures`), so the regression is on main and is R11-HOTFIX-SOLVE-COST's to fix. The head read 6.7% and 6.2% above the adjacent base run in both pairs. That is inside the base's own run-to-run spread of 11.6% (2.518 vs 2.256), so two pairs do not separate the diff from noise. `tests / replay` is not in the owed set `merge_train.py owed-reds` prints.

## Raise justification
The budgets at this head, against the merge base's (37086c73d85b) `tests/structure_budgets.json`, are:
- `class_excess_loc` 17011 -> 17056.
- `max_class_loc` 7627 -> 7628.
- `module_excess_loc` 21676 -> 21714.

They are raised under mandate 6893738184 (tvofi, scope all, from 2026-11-15T11:38Z until 2026-12-15T12:00Z). Each class's and module's excess was measured by its span past `GOD_CLASS_LOC_LIMIT` 300 and `MODULE_LOC_LIMIT` 2000, at the base and at this head.

Payments tried: five in all, two taken, each listed under the raise it addresses with its measured outcome.

- **`class_excess_loc` +45**, made of MonthlyLedger +37, HeatPumpOptimizer +7 and the coordinator class +1. MonthlyLedger holds the fuel booking (`_book_fuel`), the row's fuel columns (`_fuel_columns`) and the pre-line basis stamp. HeatPumpOptimizer holds one fuel line at each of its two saving sites and the `fuel_cost` field it passes to `_build_result`. Payments tried:
  - Taken in this pass: the fee line and `_book_fuel`'s check now read `const.finite_float`, and `_finite`'s copy of it is deleted. That moved 17092 -> 17091. `score.py --diff HEAD~1 HEAD` on that commit printed `Architecture score: dS +0.0000 NULL`.
  - Taken in the prior pass: the four functions that crossed complexity 15 were brought back under it, and the redundant guard in the defrost-flag listener was dropped.
  - Not taken: moving `_fuel_columns` or `_book_fuel` to module level. That is code moved to a path this row does not measure, which `fixer.md` step 17 refuses.
  - Not taken: folding the basis stamp into `REFERENCE_BASIS`. A bump withholds every house's months, the no-wood null included.
  - Not taken: inferring the basis from a fuel line's presence. A priced month with no fire books no line, and would read `not_counted`.
- **`max_class_loc` +1**: the coordinator class gains two lines and loses one. It gains `fuel_sek_per_kwh` on the solve's `ForecastSeries` and the payload's price merge `data.update(wood_fuel_price(...))`. It loses one line of the defrost-flag listener. The payment tried:
  - At faa1de042661, the saving's price moved into the `wood_fuel` view that `wood_fuel_from_parts` builds. That deleted `wood_fuel_price` and the coordinator's merge line.
  - It measured `max_class_loc` 7630 (the raise gone), `class_excess_loc` 17091 and `module_excess_loc` 21834. `score.py --diff 180261f94a32` printed `Architecture score: dS +0.0006 IMPROVES` (`coord_footprint 2475 -> 2474`).
  - Not taken: `tests/golden.py` printed `STALE coord_all_features` with `sensors.space_heating_plan.extra_state_attributes.wood_fuel.saving_sek_per_kwh` and the same path under `dhw_heating_plan`. The two planning sensors publish that view whole, so the move would add a second firewood price beside `sek_per_kwh` on two entities. The design does not include that user-facing attribute, and the move's code gain is one line. The commit was reverted before the handoff.
- **`module_excess_loc` +38**, made of optimizer.py +30, coordinator.py +5 and sensor.py +3.
  - optimizer.py holds `_planned_fuel_sek`, the `fuel_cost` and `fuel_sek_per_kwh` fields with their comments, and the two saving sites. coordinator.py holds four imported names and the class's +1. sensor.py holds the `saving_wood_cost` attribute.
  - The payment tried is the one above, at faa1de042661: it read 21834, not taken for the same reason.
  - Not taken: computing the planned fuel inside `_build_result`. The saving is logged before the builder runs, so each solve would compute the fuel twice.

Architecture score: dS +0.0000 NULL (`score.py --diff` against the merge base: 180261f94a32 before this pass's payments and after them, and 6c57eb2ee620 at the merged head). Re-run at efbd2d06d1e2 against the new merge base 37086c73d85b: `Architecture score: dS +0.0000 NULL`.

Round 2 moved no budget: `tests/structure.py` at 214fcee22cc3 printed the same three values as at 7c412fc19c87. Round 3 moves none either: it changes no production line, and the merge of origin/main 96ddd13eff26 leaves the three deltas at +45, +1 and +38 against main's budgets (`## Figures`). The raises remain under mandate 6893738184, which runs until 2026-12-15T12:00Z.

## Forward-carry
- R11-OUTSIDE-HYBRID-SOURCE part 4 plugs into this interface:
  - Its planned heat enters `_planned_fuel_sek`'s `heat_kw` dictionary.
  - Its settled heat and cost enter the snapshot's `fuel` as `{source: [kW, cost]}`.
  - Its unpriced hours book as `<source>_unpriced_hours`.
  - Its refill cap is the refill face's first supplier, since wood declares none.

  `FUEL_BASIS_META` is stamped only for a wood house's snapshot, so a hybrid month that predates the hybrid line needs its own basis. Hybrid D7's refusal of the hybrid mode together with the wood furnace group (design note w6a) cannot be pinned here: the hybrid mode does not exist at 69c36b44489d. Part 4 pins it in `tests/config_flow_steps.py` when it lands the mode. Carry: R11-OUTSIDE-HYBRID-SOURCE
- Design M2 is not executed: its trigger is the median wood-interval ratio against the wood-free ratio on the owner's own ledger. That read needs the owner's store, which no cloud seat holds. The floor is kept on the design's argument, and arm floor measures it on the synthetic grid in the tree. Carry: dismissed: M2 reads only the owner's local store, and the design routes its trigger to the designer, not to a fixer
- The design's M1 condition "floor <= raw wherever u >= |b - 1|" is false at b=0.8, u=0.2, o=0.2 (floor error 24.00 against raw 0.00, harness line `design_condition_counterexample`). The condition that holds is u - o >= |b - 1|. The harness and the features_surface check assert that condition, so no later stage reads the wrong one. Carry: dismissed: corrected in the tree where it is measured; the design is closed

## Friction
- handoff-wip-stale: stale: `handoff-wip/r11-owner-wood-cost-saving` still held faeda96a35, which is not an ancestor of 58280d6eadec. This round pushed its step as a two-parent wrapper commit (ca08b6b1d282: tree 4b85afecc948's, parents faeda96a35 and 4b85afecc948), so the push fast-forwards without forcing the ref. Carry: dismissed: recorded for the orchestrator's round-end friction count; the code head is the plain chain on `handoff/r11-owner-wood-cost-saving`
- dispatch-resume: stale: this seat's PROMPT.md (82d4aadcf476) named head 69c36b44489d and no step ref. Its `handoff-wip/r11-owner-wood-cost-saving` already held the prior dispatch's chain at afd3f4ff7e, which merges that same head. The seat built the group a second time before its fast-forward push refused, and then resumed the chain. Carry: dismissed: recorded for the orchestrator's round-end friction count; the step ref is the resume point the brief already names
- handoff-wip-stale: stale: `handoff-wip/r11-owner-wood-cost-saving` still held the prior pass's resolved BLOCKED commit f9f2043d9492, which is not an ancestor of the pull request's head. Deleting the ref was refused. Each step was therefore pushed as a two-parent wrapper commit, its tree the step's and its parents the previous tip and the step, so every push fast-forwards. Carry: dismissed: recorded for the orchestrator's round-end friction count; the code head is the plain chain on `handoff/r11-owner-wood-cost-saving`
- handoff-wip-stale: stale: `handoff-wip/r11-owner-wood-cost-saving` still held faeda96a35, an earlier round's stop commit, which is not an ancestor of 7c412fc19c87. A fast-forward step push was rejected, and this round pushed no step rather than force the ref. Carry: dismissed: recorded for the orchestrator's round-end friction count; the code head is on `handoff/r11-owner-wood-cost-saving`

## Contribution licence
- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
