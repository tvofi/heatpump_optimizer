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

**Round 4 repair** of the blocked verdict at 18a499c9f19c (origin/verdict/4067, fdcf0abf30295e), `class-open: axis d12 unenumerated`, wood removed after months were booked with it. Six commits on 18a499c9f19c, no merge:
- **A month's wood is its own record's.** `ledger.wood_month(month, wood_configured)` is true where wood is configured now, or where the month holds anything only a wood house's snapshot books: `FUEL_BASIS_META`, the wood-free pair (`SAVINGS_WOOD_FREE_LINES`), the `savings_fuel_wood` line, or `wood_unpriced_hours`. `MonthlyLedger.savings_months` decides it once per month and passes it to both `applied_calibration` and `_fuel_columns`. So the label, the withholding, the fuel subtraction and the calibration basis are keyed on one per-month value, not on the config in force when the row is read.
- **Why calibration too.** With wood removed, the row fell back to the `meter` basis. On wood-heated intervals that basis cancels wood's heat from the reference, while the fuel line still subtracts firewood: the double charge `applied_calibration`'s docstring names. The harness's `removed floor` arm reads 32.0 SEK at 18a499c9f19c against 72.0 with wood configured. Removing wood no longer moves that figure.
- **A mid-month wood month** (wood configured after the month's first booking, no `FUEL_BASIS_META`) read `not_counted` and withheld while wood was configured, but stated a saving of -19.21 SEK once it was removed. It is now withheld both ways.
- **The config still decides one case:** a month with no wood record on a house with wood configured now. That is the pre-line month of round 1's repair (`a wood house's month booked before the fuel line…`), and its stored record cannot say whether it burned.
- **Two old checks in `tests/features.py`** booked wood-keyed snapshots on a house without wood. Production never writes that: `wood_fuel.wood_settlement` returns `{"wood_heated": None}` without wood. Such a ledger is exactly the wood-removed row, and both checks now read it so, edited in place under the file's freeze:
  - "a no-wood row is unchanged… the pair or not" now states that a month carrying the wood-free pair reads as wood's with wood removed, equal to the wood row and unequal to the plain one.
  - "the coordinator publishes the wood floor from the house's configuration" now books `wood_heated: None` on the plain house, as production does. It still reads 75.0 and 50.0.
- **The domain probe lands** as the group harness's `removed` arm, one `RESULT` per month kind, which a later round reruns.
- **The vacuous probe's rule C** is answered under `## Mutation proof`.

Alternatives considered:
- **Stamping a wood marker on every wood booking** (a new meta). Rejected, because the four marks already cover the months that can differ. A month booked with wood from its first interval holds `FUEL_BASIS_META`. A mid-month one holds a fuel line, unpriced hours or the wood-free pair. The residue is a mid-month month whose every wood interval was fireless with no plan line: it charged no firewood, and with wood removed it reads as a plain month. A new key would change the stored document of every wood house.
- **Reading the label from the row's `fuel_sek` alone.** Rejected: an unpriced month has no fuel line, and a fireless priced month has none either but is still `estimated`.
- **Leaving calibration on the config.** Rejected: the row would subtract firewood and also cancel wood's heat through the meter basis.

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
| 11 | wood removed after months were booked with it: priced, unpriced, fireless, detector off, mid-month with a fire, mid-month fireless, mid-month unpriced, wood floor | each month's row equal to its row with wood configured: label, fuel, saving, calibration and basis; its receipt event carries the row's label; the card shows the same note and badge with no wood in the sensor or plan | features_surface "a month booked with wood reads the same row once wood is removed…"; card.mjs "a month booked with wood keeps its note and badge once wood is removed from the config, by its own row"; harness arm `removed` |
| 12 | no wood ever, read with wood absent (null of row 11) | no label, saving stated, meter basis | features_surface (same check, `_wc_old_plain`); features.py "a no-wood row is unchanged field by field…"; harness `removed null_no_record` |

Rows 11 and 12 are this round's: removing wood is the secondary-heat axis's present-to-absent move, and it reaches the calibration basis, the fuel line, the label, the receipt event and the card, each checked. The other axes (buffer, mixing valve, DHW, control surface, emitters, zones, cooling) are not reached by a month row's read. The null control is row 1 and the goldens: at round 3, `env_drift.py --all 96ddd13eff26` printed `NO UNCLAIMED DRIFT: 56 scenario(s)`. The only claimed fixture is `coord_all_features`, the one coordinator fixture that configures wood.

## Merge

The `claimnotes` driver refused `tests/golden/claimed_drift.txt` with `CONFLICTING CLAIMS: both sides rewrote the same scenario's claims`, on `coord_all_features`. The cause: main's v10.2.6 stamp emptied the R11-SEAM-product-text buffer-label claims (five scenarios), and this branch had re-stated them beside its own wood line. Resolved by hand:
- `# claims-for:` is `10.2.6`, main's line, which equals origin/main's `VERSION`.
- The five buffer-label claim lines and their comment block are dropped. They excused main's own drift, which v10.2.6 shipped and stamped.
- This branch's one claim, the `coord_all_features` R11-OWNER-WOOD-COST-SAVING line, is kept unchanged. `git diff origin/main...HEAD -- tests/golden/claimed_drift.txt` adds exactly that one line.
- `python3 tests/env_drift.py` (with no golden fixture re-recorded) printed `NO UNCLAIMED DRIFT: 5 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 5 committed fixture(s) still match what this tree computes`. CI's `--all` judges the rest.
- `tests/structure_budgets.json` was ledger-merged: `class_excess_loc` is 16973 and `module_excess_loc` is 21516, and `python3 tests/structure.py` at the head measures each one equal to its cap and prints `STRUCTURE RATCHET PASSED`. Against main, each is the branch's own delta, and its raise is under `## Raise justification`. No other budget moves.
- `tests/closures.json` was ledger-merged as a set (`inert_reads`). No production file was resolved by hand.
- `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: nothing to pin` (0 new unpinned sites against `1664b55c46`).

## Head

`0f790d5438fbafdf67ee493ef16f7fc20ba7fccc` is a two-parent merge of origin/main `1664b55c46` into the previous head `efbbad0e09f5`. It was made with the repository's merge drivers on (claimnotes, ledgermerge). The reviewed code is unchanged; `## Merge` gives the one conflict it resolved. Measured at 2026-12-10T03:41Z, at origin/main `1664b55c46`.

### Previous head

`efbbad0e09f5efc9de6729406cc9a43186d079c2` merges the authored code head `7c927f420938d68ecfef94d6847f25d542b0fc29` and then merges origin/main `44bcd60824` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

Head `7c927f420938d68ecfef94d6847f25d542b0fc29`: a two-parent merge of origin/main `44bcd608243a` into this PR's previous head `7dde618a53fb`, made with the repository's merge drivers on (claimnotes, ledgermerge). Merge base with origin/main: `44bcd608243a`.

The merge had one conflict. The `claimnotes` driver refused `tests/golden/claimed_drift.txt` with "CONFLICTING CLAIMS: both sides changed claims under different stamps". It was resolved by hand, line by line:
- `# claims-for:` reads `10.2.5`, main's line, which equals origin/main's `VERSION`. The `v10.2.5:` note line under it is main's too.
- Main's R11-SEAM-product-text comment block and its five claim lines (`coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal`, `coord_two_zone`, the buffer slot label) are kept byte for byte as main has them.
- This branch's one claim, the `coord_all_features` line for R11-OWNER-WOOD-COST-SAVING, is re-claimed under 10.2.5 as a second line after main's block, with its reason unchanged. `parse_claim_map` keeps every line for a scenario (#1255), so the two `coord_all_features` claims stay distinct.
- Three-dot check: `git diff $(git merge-base origin/main HEAD)...HEAD -- tests/golden/claimed_drift.txt` adds exactly that one line. `tests/golden/card_claimed_drift.txt` did not conflict, and the branch does not change it against main.

The drift rerun at this head, with `PYTHONPATH=tests/hastub`:
- `python3 tests/env_drift.py --all origin/main` and `python3 tests/golden.py` both printed `CLAIMED coord_all_features: 2 leaves moved`. The two leaves are `data.wood_fuel_sek_per_kwh` and `sensors.monthly_savings.extra_state_attributes.saving_wood_cost`, each "present on one side only". That is the declared direction: two new float-free leaves are added and no existing value moves.
- `coord_dhw`, `coord_grid_fee`, `coord_minimal` and `coord_two_zone` are byte-identical to origin/main. Both runs end `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 56 committed fixture(s)`.
- `python3 tests/env_drift.py --claims-only origin/main` printed `claims hygiene: origin/main ok`. No claim was dropped: this branch's claim still moves.
- `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`. `mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: nothing to pin`. `tests/doc_claims.py` printed `ALL 462 checks PASSED`.

The reviewer reads the delta `7dde618a...7c927f420938`. It is main's commits plus the one claim line above. No production line of this branch changed.

The rounds below describe earlier heads; their figures are not re-taken at this head unless this note says so.

`da591ca2f02f9cb542bafc4e0ecd398703327813` merges the authored code head `a420f1ef83c69569ef6bb46c833e32bf0a9052b7` and then merges origin/main `d6da72aa8c` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

Head `a420f1ef83c69569ef6bb46c833e32bf0a9052b7`: a two-parent merge of origin/main `14c9247afee4` into the previous head `f1c73a52f19a`, made with the repository's merge drivers on (claimnotes, ledgermerge). origin/main was at `14c9247afee4` on 2026-12-09T11:04Z. Merge base with origin/main: `14c9247afee4`.

The merge had one conflict, resolved by hand:
- `tests/features_surface.py`, the hunk after the optional-sensor ad-shapes block (`R.section("firewood's estimated cost against the metered saving ...")` on this side, `R.section("R11-MUTPIN-narrative: ...")` on main's): both sides appended a new section at the same point. Both are kept whole, this branch's section first, then main's. No check is dropped or edited. `git show <rev>:tests/features_surface.py | grep -c '^R.check('` reads 93 at the merge base `436c55a49131`, 113 at `f1c73a52`, 95 at origin/main and 115 at the head: 93 + 20 + 2 = 115.

`tests/closures.json` was resolved by the `ledgermerge` driver. The card JS, `tests/card.mjs` and `tests/card_browser.mjs` merged with no conflict.

The reviewer reads the delta `39b80264...a420f1ef`. It is main's commits plus the one resolved hunk above; no production line of this branch changed.

The rounds below describe earlier heads; their figures are not re-taken at this head unless `## Figures` says so.

Head `58ad8fb508c2f3aa117977d6bd7a84c504bb8632`: the orchestrator re-issued `1cec500e3e7996fac7a35b258456d13b5bfb2edd` with the same tree and parents and tvofi's numbered identity, its tool-attribution trailer and Cursor Agent author removed. It merges origin/main at e55e4ede into the previous head 19884a81 and records class_excess_loc and max_class_loc; the budget raise owes a fresh approval at this head. This head has no review yet; one is owed through `bus.sh dispatch`.

`19884a81883c1eda50cd68f967eaa81dbcd9534e` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

16a2613e1d2d727ab388d99f24f09a19e090baa3. Its chain over 18a499c9f19c, the frozen PR head, with no merge: 51b5c05c08 (the fix and the budget), 08e382e5ee (the mid-month rows), 7c6b27bf02 (comment ratchet), fa3a47e0fd (the harness arm), 95bb9fd74a (the two features.py checks), 0ac5147ba4 (the re-derived pins). Merge base with origin/main: 004f30d3f57a, which was origin/main's tip on 2026-12-05T20:41Z. The figures under this round were taken at 0ac5147ba4c0 unless a line names another commit.

Round 3 head:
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

The vacuous probe's two rule C line reverts, re-measured at the head `7c927f420938` because the merges moved their lines (6187 -> 6188, 9895 -> 9894). The run was `mutant_run.py --probe --in-place --diff 44bcd608243a...HEAD --spec <the two LINE_REVERT specs from vacuous_probe.py --spec-out> --cmd 'python3 tests/features_surface.py'` (`PYTHONPATH=tests/hastub`):
- `PROOF coordinator.py:6188:LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (`coordinator.py:6188 LINE_REVERT` killed-by tests/features_surface.py)
- `PROOF coordinator.py:9894:LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (`coordinator.py:9894 LINE_REVERT` killed-by tests/features_surface.py)

At `a420f1ef83c6` the same two reverts sat at lines 6187 and 9895, with the same PROOF result.

The same specs run in the default git-archive copy with `--cmd 'python3 tests/features.py'` printed `UNMEASURED NULL` (see `## Friction`).

**Round 4** (measured at 7c6b27bf02; `ledger.py` holds the same lines at the head):
- **Failing test first:** with 18a499c9f19c's `ledger.py`, `features_surface.py` printed `1 of 524 FEATURE CHECKS (surface) FAILED`, the wood-removed check. With the fix it printed `ALL 524 FEATURE CHECKS (surface) PASSED`.
- **The fix's own reverts**, `mutant_run.py --probe --diff 18a499c9f19c...HEAD --mutant '<file>:<line> LINE_REVERT' --cmd 'python3 tests/features_surface.py'` with `PYTHONPATH=tests/hastub`:
  - `PROOF custom_components/heatpump_optimizer/ledger.py:583 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (the calibration call reads `wood_configured`).
  - `PROOF custom_components/heatpump_optimizer/ledger.py:597 LINE_REVERT: …` (`_fuel_columns` gets `wood_configured`).
  - `PROOF custom_components/heatpump_optimizer/ledger.py:633 LINE_REVERT: …` (the pre-line clause reads `wood_configured`).
  - `PROOF custom_components/heatpump_optimizer/ledger.py:635 LINE_REVERT: …` (the label reads `wood_configured`).
  - `ledger.py:622 LINE_REVERT` (the parameter renamed back) and the added `wood_month` lines are not 1:1 reverts. The predicate's terms are mutated by hand below.
- **Hand mutants of `wood_month`**, `mutant_run.py --spec <spec> --cmd 'python3 tests/features_surface.py'` at 7c6b27bf02. It printed `SURVIVED NULL`, then:
  - `KILLED wm_config_only` (`return wood_configured`).
  - `KILLED wm_no_basis` (drop `FUEL_BASIS_META in meta`).
  - `KILLED wm_no_wood_free` (drop the wood-free pair).
  - `KILLED wm_no_fuel_line` (drop the wood fuel line).
  - `KILLED wm_no_unpriced` (drop wood's unpriced hours).
  - At 51b5c05c08, before the mid-month rows were added, `wm_no_wood_free` and `wm_no_unpriced` had SURVIVED. Every test month then also held `FUEL_BASIS_META` or a fuel line. 08e382e5ee adds the mid-month months marked by each term alone.
- **The vacuous probe's rule C**, at the head against the merge base 004f30d3f57a: `vacuous_probe.py --spec-out` wrote 12 reverts. `mutant_run.py --spec <that> --cmd "bash -c 'PYTHONPATH=tests/hastub python3 tests/features_surface.py && PYTHONPATH=tests/hastub python3 tests/features_plan.py'"` printed `SURVIVED NULL`, then one line per revert:
  - `coordinator.py:9886 LINE_REVERT`: KILLED.
  - `ledger.py:222 LINE_REVERT`: KILLED.
  - `ledger.py:397 LINE_REVERT`: KILLED.
  - `ledger.py:398 LINE_REVERT`: KILLED.
  - `ledger.py:583 LINE_REVERT`: KILLED.
  - `ledger.py:602 LINE_REVERT`: KILLED.
  - `ledger.py:608 LINE_REVERT`: KILLED.
  - `ledger.py:609 LINE_REVERT`: KILLED.
  - `notifier.py:324 LINE_REVERT`: survives that driver. It is KILLED by the UX-4 events block of `tests/features.py`: `mutant_run.py --spec <it> --cmd "python3 tools/audit/seat/features_block.py '# R9-UX-4 (#1795)' '# -- the registered surface: wiring'"` printed `SURVIVED NULL` and `KILLED notifier.py:324:LINE_REVERT`. The killing check is "UX-4 each event carries exactly the data keys the module declares for it". It reads fired keys less `OPTIONAL_EVENT_DATA`, so a receipt firing `saving_wood_cost: null` fails it.
  - `ledger.py:379 LINE_REVERT` (`pending: Mapping[str, Any]` back to `dict[str, float | None]`): SURVIVED, equivalent. It is an annotation, and nothing reads annotations at run time.
  - `ledger.py:421 LINE_REVERT` (`-> bool:` back to `-> None:`): SURVIVED, equivalent, for the same reason.
  - `ledger.py:436 LINE_REVERT` (`return False` back to `return`): SURVIVED, equivalent. The one caller, `observe_spot_and_settle_savings`, reads the result only by truth, and `None` is falsy as `False` is.

  These three have no `survivor_triage` record. That ledger is keyed `FILE:SCOPE KIND DIGEST` on `mutation_table.py`'s own operators (`_TRIAGE_KEY`), and LINE_REVERT is not one of them, so a record for it would name no site the inventory generates. The `--pin-killed` run refuses exactly that (see the stale pins below). Their disposition is here.
- **Pins:** the rename moved two pinned lines of `_fuel_columns`. `mutation_table.py --pin-killed --base origin/main --jobs 2 --scripts tests/features_surface.py,tests/typing_ruler.py,tests/guard_pins.py` first refused (`disposition names no site the inventory generates`, `BOOLOP 7f3de534` and `GUARD_OFF ebad9247`). With those two dropped, it printed `PIN KILLED: 2 pinned, 0 left unpinned`: `ledger.py:633 BOOLOP` and `ledger.py:635 GUARD_OFF`, each `killed by tests/features_surface.py`, null `ledger.py:41 NULL_COMMENT` surviving every driver.
- **The card row** (`card.mjs`, after `tests/plan_view.py`): the check's removed rows also had their own `saving_wood_cost` deleted, which is what 18a499c9f19c's ledger writes for them. With that one-line test edit, `node tests/card.mjs` printed `FAIL a month booked with wood keeps its note and badge once wood is removed from the config, by its own row` and `1 CARD CHECK(S) FAILED`. Unedited, it printed `ALL CARD CHECKS PASSED`.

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
none: at the head, `mutation_table.py --pin-killed` printed `PIN KILLED: 2 pinned, 0 left unpinned` against the ratchet base 004f30d3f57a, at `991 unpinned site(s) of 8855 candidate sites, 989 at the ratchet base` before its drive; the two are this round's re-pins. The rule C survivors `ledger.py:379`, `ledger.py:421` and `ledger.py:436` are LINE_REVERT reverts, not inventory sites, disposed under `## Mutation proof`. Earlier rounds: the pin run above printed `0 left unpinned` against the ratchet base 180261f94a32, at `1053 unpinned site(s) of 8760 candidate sites, 1050 at the ratchet base` before its last drive. The 1050 base sites are not this diff's. This round adds no drawn `.py` site beyond the two `--list` names above: `notifier.py:40` is an import, and `notifier.py:103` is not this diff's line.

## Null control

- **Round 4:** the reviewer's probe `ev/probe_wood_removed.py` (sha1 174e6511624bf754fa16b31d259eb48465349a09, from origin/verdict/4067), run with `PYTHONPATH=tests/hastub:custom_components:tests`:
  - At 18a499c9f19c (git archive): `priced, wood removed later: {'savings_sek': -78.42, 'fuel_sek': {'wood': 118.42}, 'saving_wood_cost': 'ABSENT'}` and `unpriced, wood removed later: {'savings_sek': None, 'fuel_sek': 'ABSENT', 'saving_wood_cost': 'ABSENT'}`.
  - At the head: the same two read `'saving_wood_cost': 'estimated'` and `'not_counted'`, with the same figures.
  - Null at both ends: `wood configured` reads `estimated` and `not_counted` with the same figures.
  - **A month with no wood record** read with wood absent carries no label and keeps its saving (`_wc_old_plain`; harness `removed null_no_record: ok label ABSENT`). Read with wood configured it is still withheld as `not_counted`, the pre-line row.
  - **Houses without wood:** the no-wood `coord_*` goldens are byte-identical. `GOLDEN_MODE=drift tests/golden.py` printed `NO UNCLAIMED DRIFT: 56 scenario(s) checked against 004f30d3f57a…` and `NO STALE FIXTURE: 56 committed fixture(s)`. `GOLDEN_MODE=drift tests/env_drift.py --all 004f30d3f57a` printed `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56 committed fixture(s)`. The claim files are untouched by this round (`git diff 18a499c9f19c HEAD -- tests/golden/` prints nothing).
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

Taken at the head `a420f1ef83c6`, `PYTHONPATH=tests/hastub`, this host (linux), 2026-12-09:
- `python3 tests/features_surface.py`: `ALL 597 FEATURE CHECKS (surface) PASSED`, rc 0. The null control for "both sections kept": the `^R.check(` count is 93 at the base, 113 at `f1c73a52`, 95 at origin/main and 115 at the head; a dropped side would read 113 or 95.
- `python3 tests/features.py`: `ALL 6462 FEATURE CHECKS PASSED`, rc 0.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, rc 0.
- `python3 tests/entities.py`: `ALL 2926 ENTITY CHECKS PASSED`, rc 0.
- `python3 tests/harness_headers.py`: rc 0.
- `python3 tests/plan_view.py`, then `node tests/card.mjs` (`ALL CARD CHECKS PASSED`) and `node tests/card_drift.mjs` (`card_drift: identical in all 50 states`): rc 0 each. The card JS and both card tests merged with no conflict.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`: rc 0 at a420f1ef83c6. Code and closures steps were skipped under the owner's ruling; CI is the authority.
- `vacuous_probe.py` (proto/vacuous-probe) at the head printed rule A 0, rule B 0, rule C 2: `coordinator.py:6187` and `coordinator.py:9895` LINE_REVERT, each killed, `PROOF` lines under `## Mutation proof`.

The figures of earlier rounds below describe earlier heads.

**Round 4,** at 0ac5147ba4c0 unless a line names another commit (each Python script with `PYTHONPATH=tests/hastub`, the gate's with `GOLDEN_MODE=drift GOLDEN_REF=004f30d3f57a`):
- **Scope of this round's delta:** `python3 tests/closure.py select --diff 18a499c9f19c --workdir <dir>` printed `MODE: SCOPED -- 29 script(s) run, 11 scoped out`. Against the merge base, `--diff 004f30d3f57a` printed `MODE: SCOPED -- 35 script(s) run, 5 scoped out`; the six it adds are left to CI, and this round's delta reaches none of them.
- **All 29 `scope.run` scripts exited 0.** They ran three at a time from 7c6b27bf02. `tests/features.py`, `tests/entities.py`, `tests/doc_claims.py`, `tests/harness_headers.py` and `tests/structure.py` were re-run at 0ac5147ba4c0, after the later commits. The figures:
  - `tests/features.py`: `ALL 6461 FEATURE CHECKS PASSED` at 0ac5147ba4c0. At 7c6b27bf02 it printed `2 of 6461 FEATURE CHECKS FAILED`, the two checks rewritten in 95bb9fd74a.
  - `tests/entities.py`: `ALL 2896 ENTITY CHECKS PASSED` (this includes the features.py freeze and `claims-for` equal to `VERSION`).
  - `tests/features_surface.py`: `ALL 524 FEATURE CHECKS (surface) PASSED`.
  - `tests/features_plan.py`: `ALL 121 FEATURE CHECKS (PLAN SEAM) PASSED`.
  - `tests/doc_claims.py`: `ALL 449 checks PASSED`. At 08e382e5ee it printed `1 of 449 checks FAILED`, the comment ratchet on two new sentences; 7c6b27bf02 split them.
  - `tests/harness_headers.py`: `ALL 112 HARNESS HEADER CHECKS PASSED`.
  - `tests/golden.py`: `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56 committed fixture(s)`.
  - `tests/guard_pins.py`: `ALL 444 GUARD PIN CHECKS PASSED`.
  - `tests/finite_boundary.py`: `ALL 127 FINITE BOUNDARY CHECKS PASSED`.
  - `tests/typing_ruler.py`: `ALL 12 typing-ruler source checks PASSED`.
  - `node tests/card.mjs`, after `tests/plan_view.py`: `ALL CARD CHECKS PASSED`.
  - `node tests/card_drift.mjs`: `card_drift: identical in all 50 states`.
  - The browser lane was not run: this round changes no card source, only `tests/card.mjs`.
- **Kernels:** `bash tools/audit/seat/cloud-setup.sh --kernels bash -c 'PYTHONPATH=tests/hastub python3 tests/features_surface.py'` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- **Harness:** `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_owner_wood_cost_saving.py` (sha1 c5dc673786e02b70db61bc2063248ac3ee14d030 at the head) has the new `removed` arm:
  - At the head it exits 0 with `RESULT summary: 0 failed []`. Each of the eight month kinds prints `ok`, e.g. `removed priced: ok label estimated saving -78.42 fuel {'wood': 118.42} basis wood_floor` and `removed floor: ok label estimated saving 72.0 fuel None basis wood_floor`.
  - At 18a499c9f19c (git archive) it exits 1 with `RESULT summary: 8 failed`, e.g. `removed priced: FAIL label ABSENT … basis meter`, `removed mid_fire: FAIL label ABSENT saving -19.21` and `removed floor: FAIL label ABSENT saving 32.0 … basis meter`.
  - `null_no_record` reads `ok label ABSENT` at both ends.
  - The other 40 `RESULT` lines are identical at both ends: `diff` of them printed nothing (`PRIOR_ARMS_IDENTICAL`).
- **Seams of the class.** The class is "a month row's wood read from the config in force at read time". Its enumerator is `grep -rn "wood_configured\|wood_furnace_on(" custom_components/heatpump_optimizer --include=*.py`, which returns 19 lines. Dispositions:
  - `ledger.py` `applied_calibration` (two lines): it now receives the per-month `wood`. Closed in this diff.
  - `ledger.py` `wood_month` (two lines) and `savings_months`'s `wood = wood_month(...)`: the one place the config enters a row, only for a month with no wood record. Closed in this diff.
  - `ledger.py` `savings_months`'s signature: closed in this diff.
  - `coordinator.py` `savings_months(…, wood_configured=wood_furnace_on(...))`: feeds `wood_month`. Closed through it.
  - `wood_fuel.py` `wood_furnace_on` itself, and its read in `wood_settlement`: booking time, where the snapshot records the config the interval was settled under. Not a read-time row read.
  - `wood_fuel.py` `wood_fuel_ready`, `show_whatif`, the what-if horizon's guard and the payload's price key: the live plan and the sensor's state label, not a month row. Round 2's verdict allows the sensor's state label.
  - `config_flow.py` (two lines), `coordinator.py` 1525 and 5020, `topology.py` and `thermal_model.py`: live configuration and control, not a month row.
- **Structure:** `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`, with `class_excess_loc=17041`, `max_class_loc=7628` and `module_excess_loc=21709` (`## Raise justification`).
- **Architecture score:** `python3 tools/audit/archscore/score.py --diff 18a499c9f19c HEAD` printed `Architecture score: dS +0.0000 NULL`. So did `--diff 004f30d3f57a HEAD`.
- **Vacuous probe:** `python3 /tmp/vp.py --repo . --head HEAD --base 004f30d3f57a --body <this body>` printed `VACUOUS-PROBE: PASS -- 7 changed production file(s); rule A 0, B 0, C 0 (12 line revert(s), 0 hand-owed)`. With an empty body it printed `FAIL … C 12`.
- **Merge:** `git merge-tree --write-tree origin/main HEAD` exited 0, with origin/main at 004f30d3f57a on 2026-12-05T20:41Z. That equals the merge base, so this round does not merge main.
- **prepr:** `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body>` (scoped, fixer.md step 5) printed `PRE-PR: 0ac5147ba4c03d6b3cb5f0669b4d938f8a49b406 … rc=0`, with `CI PREDICT: no closures, fast, governance or instrument red predicted against 004f30d3f57a`. Its `diff mutants` step was skipped (`MUTANT_CMD unset`): the fix's lines are mutated by probe and by spec under `## Mutation proof`. Its `unpinned sites` step printed `the diff adds no unpinned mutation site`.
  - The first run at the same head refused `ci predict` (`1 predicted red(s) on governance / instrument-self-tests`, the `bus.sh --self-test` replay, rc 1 at the head) and `pr-body` (a Friction line's format). This round changes no `bus.sh` input. Run alone, `bash tools/audit/seat/bus.sh --self-test` printed `bus self-test: 261 checks, 0 failed`. The second run, with only the body's Friction line fixed, predicted no red. The replay ran while three of this round's background jobs shared the 4-core host.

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
- `governance / instrument-self-tests`: main's red, proven at main 44bcd608 (`owner_only_channel` SCOPES null; `check_scopes --self-test` D1/D2) and cured by hotfix #4209. This merge does not touch its inputs, and it is not this pull request's to repair.
- `tests / browser`, at 58280d6eadec: the two fixture checks above, fixed in this round. A cheaper detector already exists: `fixer.md` step 5 runs `tests/card_browser.mjs` locally on a `GRID_SURFACE` diff, at about 5 min on this host. Round 2 changed the card and ran `tests/card.mjs`, but not the browser lane. Process state (b): the step existed and was not followed. No new countermeasure: a prepr step would add about 5 min to every card pull request to catch what the contract already requires.
- `tests / fast (3.14, 2/4)`: `tests/doc_claims.py`'s comment ratchet refused one long unit in `tests/features_surface.py`. Fixed in this pass: the comment is split, and the script prints `ALL 449 checks PASSED`. The cheaper detector already exists and costs 40 s locally: `tests/doc_claims.py` is in this diff's `scope.run`. Process state (b): the comment landed in efe88ff059, after the last scoped gate run that included `doc_claims.py`, and no later run re-executed it. No new countermeasure: the fixer contract already requires the scoped gate on the handoff head.
- `tests / mutation`: CI refused 22 diff-added unpinned sites (`MUTATION TABLE REFUSED -- 1072 unpinned site(s) against 1050`). Fixed in this pass: 21 sites remain after the fee line's change, and all 21 are pinned (`## Mutation proof`). The cheaper detector already exists: `mutation_table.py --pin-killed`, which `fixer.md` step 2 owes before the handoff. Its seam-driver run cost 15 min on this host. Process state (b): the prior pass left the sites to the CI lane. No new countermeasure: the contract already names this step.
- `budget-raise-gate / budget-raise-gate`: red by design until a decisive review at the head. The approval is the check, so no cheaper detector exists. The remaining raises and every payment tried are under `## Raise justification`. The `max_class_loc` raise has no payment that improves the architecture, which is recorded there too.
- `tests / replay`: this diff does not cause it. The merge base fails the same fixture on the same host (cpu_ratio 2.518 and 2.256 against their budgets; `## Figures`), so the regression is on main and is R11-HOTFIX-SOLVE-COST's to fix. The head read 6.7% and 6.2% above the adjacent base run in both pairs. That is inside the base's own run-to-run spread of 11.6% (2.518 vs 2.256), so two pairs do not separate the diff from noise. `tests / replay` is not in the owed set `merge_train.py owed-reds` prints.
- `tests / nightly-status`: main's scheduled nightly red (run 48199695425), not caused by this diff. It is unrequired and outside the set `merge_train.py owed-reds` prints. #4183 owns it.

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


**Round 4 raises `class_excess_loc` by one more line**, 17040 -> 17041, so it reads +46 against main's 16995. The line is `wood = wood_month(self.months[key], wood_configured)` in `MonthlyLedger.savings_months`, the one per-month decision this round's repair is. `max_class_loc` and `module_excess_loc` do not move. Payments tried, each measured with `tests/structure.py`:
- **Taken:** the new docstring sentence was reflowed so the docstring keeps its line count. The first draft had read 17042.
- **Taken:** the configured test moved into `wood_month` as its first term. With it inline in `savings_months` (`wood_configured or wood_booked(...)`), `functions_cc_over_15` read 26 against 25, because `savings_months` crossed complexity 15.
- **Not taken:** folding the call into the calibration call as a walrus (`…, wood := wood_month(...))`). Not measured: it would hide an assignment that a later line reads inside an argument list. That is a step-17 shape, a metric moved without improving the code.
- **Not taken:** computing the row's wood, calibration and fuel in a module-level function. That is code moved to a path this row does not measure.

`score.py --diff 18a499c9f19c HEAD` printed `Architecture score: dS +0.0000 NULL`. The raise is under mandate 6893738184 (scope all, until 2026-12-15T12:00Z), and its reason is in 51b5c05c08's commit message.

## Forward-carry
- R11-OUTSIDE-HYBRID-SOURCE part 4 plugs into this interface:
  - Its planned heat enters `_planned_fuel_sek`'s `heat_kw` dictionary.
  - Its settled heat and cost enter the snapshot's `fuel` as `{source: [kW, cost]}`.
  - Its unpriced hours book as `<source>_unpriced_hours`.
  - Its refill cap is the refill face's first supplier, since wood declares none.

  `FUEL_BASIS_META` is stamped only for a wood house's snapshot, so a hybrid month that predates the hybrid line needs its own basis. Hybrid D7's refusal of the hybrid mode together with the wood furnace group (design note w6a) cannot be pinned here: the hybrid mode does not exist at 69c36b44489d. Part 4 pins it in `tests/config_flow_steps.py` when it lands the mode. Carry: R11-OUTSIDE-HYBRID-SOURCE-P4
- Design M2 is not executed: its trigger is the median wood-interval ratio against the wood-free ratio on the owner's own ledger. That read needs the owner's store, which no cloud seat holds. The floor is kept on the design's argument, and arm floor measures it on the synthetic grid in the tree. Carry: dismissed: M2 reads only the owner's local store, and the design routes its trigger to the designer, not to a fixer
- The design's M1 condition "floor <= raw wherever u >= |b - 1|" is false at b=0.8, u=0.2, o=0.2 (floor error 24.00 against raw 0.00, harness line `design_condition_counterexample`). The condition that holds is u - o >= |b - 1|. The harness and the features_surface check assert that condition, so no later stage reads the wrong one. Carry: dismissed: corrected in the tree where it is measured; the design is closed

## Friction
- mutant-copy-unmeasured: unclear: `mutant_run.py` read `python3 tests/features.py` as exiting 1 on the unedited git-archive copy, while the worktree run passes. `--in-place` with `tests/features_surface.py` read both, `PROOF`. Carry: dismissed: recorded for the orchestrator's round-end friction count
- handoff-wip-stale: stale: `handoff-wip/r11-owner-wood-cost-saving` still held ca08b6b1d282, round 3's wrapper commit, which is not an ancestor of 18a499c9f19c. This round again pushed each step as a two-parent wrapper commit, its tree the step's and its parents the previous tip and the step. Carry: dismissed: recorded for the orchestrator's round-end friction count; the code head is the plain chain on `handoff/r11-owner-wood-cost-saving`
- mutant-probe-cmd: unclear: `mutant_run.py --probe` read `--cmd "bash -c '…features_surface.py'"` as naming no tracked script, and printed `VACUOUS … rule A: killed by no tracked file`, although each mutant was killed. Passed as `--cmd 'python3 tests/features_surface.py'`, with `PYTHONPATH` exported, it printed `PROOF`. Carry: dismissed: recorded for the orchestrator's round-end friction count; the instrument's `cmd_scripts` reads the argv it is given
- handoff-wip-stale: stale: `handoff-wip/r11-owner-wood-cost-saving` still held faeda96a35, which is not an ancestor of 58280d6eadec. This round pushed its step as a two-parent wrapper commit (ca08b6b1d282: tree 4b85afecc948's, parents faeda96a35 and 4b85afecc948), so the push fast-forwards without forcing the ref. Carry: dismissed: recorded for the orchestrator's round-end friction count; the code head is the plain chain on `handoff/r11-owner-wood-cost-saving`
- dispatch-resume: stale: this seat's PROMPT.md (82d4aadcf476) named head 69c36b44489d and no step ref. Its `handoff-wip/r11-owner-wood-cost-saving` already held the prior dispatch's chain at afd3f4ff7e, which merges that same head. The seat built the group a second time before its fast-forward push refused, and then resumed the chain. Carry: dismissed: recorded for the orchestrator's round-end friction count; the step ref is the resume point the brief already names
- handoff-wip-stale: stale: `handoff-wip/r11-owner-wood-cost-saving` still held the prior pass's resolved BLOCKED commit f9f2043d9492, which is not an ancestor of the pull request's head. Deleting the ref was refused. Each step was therefore pushed as a two-parent wrapper commit, its tree the step's and its parents the previous tip and the step, so every push fast-forwards. Carry: dismissed: recorded for the orchestrator's round-end friction count; the code head is the plain chain on `handoff/r11-owner-wood-cost-saving`
- handoff-wip-stale: stale: `handoff-wip/r11-owner-wood-cost-saving` still held faeda96a35, an earlier round's stop commit, which is not an ancestor of 7c412fc19c87. A fast-forward step push was rejected, and this round pushed no step rather than force the ref. Carry: dismissed: recorded for the orchestrator's round-end friction count; the code head is on `handoff/r11-owner-wood-cost-saving`

## Contribution licence
- [x] I certify the three points of the contributing guide's licence section.
Third-party: none





