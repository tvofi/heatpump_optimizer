Fix review: blocked 683dda074a8f12d357013a05e8cfdab3196d5d35 harness: the replay house issue-r12-combi-layered is built without a combi store

# review-records-v12

Head `683dda074a8f12d357013a05e8cfdab3196d5d35` against `e8abc421c1`. First round. 36 files, none under `custom_components/`, `tests/` or `tools/`. One harness input blocks (B1). `finish.sh` has a false pass that the planned next pull request will hit (F1), and v12.0.0 leaves an empty repair notice behind (P1). Neither is in this diff; both need repair before the tag. Everything else is a note under `merge`, to be taken in the same push.

The harnesses here are mine. Four fact-checks were done by helpers. I re-ran what I mark "re-run"; the rest is their reading, and "not verified" means what it says.

## Blocks

**B1. `dev/audit/config/bundles.json`, `issue-r12-combi-layered`: no combi store is built.** (re-run) The entry sets `dhw_combi_tank_enabled`, which #5033 retired. `ThermalParameters.from_config` on it gives `one_store` False, 180 L and 600 L: two separate tanks. The replay builds the entry as it stands (it does not call the migration `store_as_two_tanks`) and the validators print nothing, so round 13 would replay a separate-tank house under the name of the layered tank. Its type is `tank_in_tank`, which is not the layered model either. Exact replacement, run: `one_store` True, both halves 375 L, lower probe read, no validator error:

    {"install": "issue-r12-combi-layered", "config": {"combi_store": "layered", "buffer_tank_volume": 375.0, "buffer_tank_temp_entity": true, "dhw_tank_volume": 375.0, "mixing_valve_mode": "manual", "heat_pump_max_outlet_temp": 60.0}},

For tank in tank, the same with `"combi_store": "tank_in_tank", "combi_dhw_effectiveness": 0.9, "combi_potable_volume_l": 150.0` (run too: `one_store` True).
Carry: #3394

## Outside this diff, before the tag

**F1. `finish.sh` calls main "the rehearsed tree" when it is not.** (re-run) It compares the rehearsed tree with the `--batch` merge, not with main. I put one more merge on main after #5033, doubling the cooling rate in `tank_memory.py` `cooled()`. Result: `main after the batch is the rehearsed tree`, `ok objective`, **exit 0**. It reused the old logs of regret, operation and generality for the changed product, and left out `entities.py` and `doc_claims.py`. The small pull request planned after #5033 is exactly this case. Replace in the line that sets `d=`:

    d=$(git diff --name-only "$REHEARSED" "$MAIN" | wc -l)

and in its NOTE `${batch_s:0:10}` by `$MAIN`. `updated-for:` should then name main's last merge: `s/^updated-for: .*/updated-for: $(git rev-parse "$MAIN")/`.
Carry: #3394

**F2. `finish.sh` accepts a wrong `--records`.** (re-run) With `--records 5031` it reports "and #5031's own", writes no row for the records pull request, and exits 0. Add after the argument check:

    [ "$rec" != "${late%%:*}" ] && [ "$rec" != "${batch%%:*}" ] || { echo "REFUSE: --records names a product merge"; exit 2; }

Carry: #3394

**F3. `finish.sh` does not see an unbracketed placeholder.** (re-run) `TBD: figure to be filled. <PR number>. #5031 is merged as deadbeef.` in `closing-records.md` gave "no marked place". Add a scan of added lines: `git diff "$MAIN" HEAD | grep -nE '^\+.*(\bTBD\b|\bTODO\b|<PR number>)'`, and fail on a hit.
Carry: #3394

**P1. v12.0.0 leaves a repair notice without text.** (code read, not run in Home Assistant) v11.3.5 raises `combi_store_direct_slab` as persistent (`mixing_valve.py:150`, `setpoint_check.py` `report`). At `e8abc421c1` the name is nowhere in the package: the text is gone and nothing clears the notice. `setup_history.async_repairs` clears only two others. Replace its tuple; `clear_issue` without an entry drops the notice for every holder:

    for retired in ("floor_return_implausible", "return_sensor_shared", "combi_store_direct_slab"):
        issues.clear_issue(hass, retired)

It is a product change: it belongs in #5033 or the small pull request after it, with a test.
Carry: #3394

## 1. Policy texts against the rulings

- `audit-find.js`, `D0.md`, `D3.md`, `D7.md`, `D14.md` and `scopes.json` are unchanged since the reviewed `40656e6acd`. `COMMON.md` changed in two sentences; both say the ruling and no more, and the first cures that review's note 1.
- The quotes of "yes to all three" match comment 8241494719 word for word.

**Note: record: N1. The ruling behind the finder texts is not in `RULINGS.md`,** though `COMMON.md` cites "(tvofi, 2026-12-31)". It is in the message of `40656e6acd` only; I found none on #3394. Add under "Round scope and the objective":

    - 2026-12-31 (what a round's finders cover): "All finders, in every round,
      should always cover the full universe of that dimension. Rerunning on old
      ground can find new bugs"

Carry: #3394

**Note: record: N2. Quotes with no second copy.** Not found on origin (tree, recent branches searched, #3394 since 29 December): the 30-minute limit, the Plan v47 answers, the second half of "Move all of it", both assistant rulings, "Take over the lead", the two design defects, "offloading github ci", "yes to all but you approve policy", the first sentence of "Changed my mind", "The big batch stays", "Keep D15 local", "not the mechanical html", "Dont take the batch over", "Split it that way". That does not make them wrong; only the lead's session can confirm them. Add once above the first: "Said in the lead's session on 30 December; where no comment is named, this file holds the only copy."
Carry: #3394

**Note: privacy: N3.** "from this Mac" in the D15 quote names a private machine. Put "[...]" in its place if the owner wishes.
Carry: #3394

## 2. Truth

### HANDOVER.md, "Round 13 Prework Index"

**Note: record: N4. The dependency branches read as approved and ready; they are not.** (re-run) `probe/pre-t-review-r13-ha-deps-2` blocked both second versions. The `55c2b7f00858` that the "approval" names is the merge of #5019, and neither bundle file is in the tree. Replace the bullet and its two children:

    - **Post-`v12.0.0` dependency auto-merge**, not ready to open, each needs a merge verdict first: `handoff-wip/r13-ha-deps-pr1` (`b1b9164b9228`) and `handoff-wip/r13-ha-deps-pr2` (`0774e1613628`).

Carry: #3394

**Note: record: N5. The bridge bullet names private places** (`$STATE/...`, `CT 121`) and a `finder` role the helper did not find in that tool. Replace: "- **Finder seat routing for round 13** is on #3394."
Carry: #3394

**Note: record: N6. Smaller lines.**
- "The 10 `origin` branches": `design/r13-help-page-v2` (`d0a5958696e0`) is product work too. Put 11 and add it.
- The scopes command stops at a missing `--repo` (re-run). Put `python3 -I tools/audit/check_scopes.py --repo . --round 13`, "which fails until round 13's start evaluation is in the tree".
- Mockups: "are held by the owner; they are not in the tree."
- Six checks: `codeowners_gap.py` is at `dev/audit/rounds/round6/D11/fix/codeowners_gap.py`, the card at `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`.
Carry: #3394

### Root-cause notes

**Note: record: N7. `R12-FRICTION-CI-RED.md`** credits an early-red guard that "landed mid-round". (re-run) `merge_train.py:742-745` says of `first_owed_red` that no seat calls it live. Replacements:
- Section 3: "**(c)**: the dispatch check existed and ran. An early return on an owed red was replayed over past dispatches and is not enabled."
- Section 4, end: "Both read 0; what lowered the count is not established."
- Section 6: "**Recorded refusal.** The early return stays disabled. Proposed: close #3656, which is open."
- Its windows are nested, not consecutive: "two readings of 24 and 25 December on nested windows".
Carry: #3394

**Note: record: N8. `R12-FRICTION-CLOSEOUT.md`** says #3369 met its exit rule. (re-run) The change `e3fb3787e8` is first in v11.3.0; the helper dates all three readings before it. Replace the outcome: "No weekly window after the change has been read, so #3369 stays open."
Carry: #3394

**Note: record: N9. `R12-FRICTION-FIXER-MD.md`** lines 33 and 49 name `mutation_table.py --driver`. (re-run) The flag does not exist; the helper names `--scripts`. Put `--scripts`.
Carry: #3394

**Note: record: N10. `R12-FRICTION-HARNESS.md`.** The null control is `fixer.md` step 3, not 6 (re-run). Cause 2 names no block that happened: "A latent gap, not a recorded block: the live-header check read only `rounds/` (#4632, repaired in #4963)."
Carry: #3394

**Note: record: N11. `R12-FRICTION-HEAD-MOVED.md`.** "142 of 147 ... were merges of `origin/main`": round 11's record says that 142 *contain* one (re-run). Put "142 of the 147 deltas contained a merge of `main`".
Carry: #3394

**Note: record: N12. "closing #N" reads as done.** #3313, #3369, #3656, #3961, #4978, #4979 and #4980 are all open (re-run). In the five friction notes put "proposed: close #N (open)", except #3369 (N8).
Carry: #3394

**Note: record: N13. Smaller figures (helper's measurement).**
- `r12-rca-three-hotfixes.md:51`: the receipt holds one exit code, `PRE-PR rc=0`, not none.
- The same, line 70: 527 merges in December, not 536; 8 such hotfixes counting #5003, not 7.
- `R12-OWNER-BUG-CAUSE.md:13`: of the 51, 45 are in `brief` or `carry` and 6 in a `resume` note.
- The same, lines 59-60: `bug-causes.json` covers 319 of the 370, not the same bugs.
- `closing-records.md:33`: "in `strings.json` and all six translation files"; English is one of the six.
Carry: #3394

Not verified, for want of a source in the tree or because it needs GitHub's run logs: CI times and run numbers in the hotfix note, the seconds and minutes in the cost tests, the PRs behind the counts of three.

### NOTES-v12.md

**Is the first section the action a user has to take? Partly.** Its first bullet is information, one action is missing and one is too wide.

**Note: notes: N14. "Do first", replacement text.**

    **Do first (combi tanks and `dhw_split` only):**
    - Combi tank owners: make a backup before you update. If you go back to v11.3.5 without one, your tank is planned as two separate tanks of half the size.
    - Combi tank owners: answer the repair notice *Tell us how your combi store behaves*. Until you answer, your tank is planned as hot water on top and heating water below. If your tank was already set as tank in tank, that is kept and no notice comes. *Hot water tank size* and *Buffer tank size* together are now the whole tank, half in each; correct them if you know better.
    - Combi tank owners: check your temperature sensors. The hot water sensor should sit near the top and the buffer sensor lower down. A single sensor is now read as the hot-water part.
    - Combi tank owners: check *Maximum buffer tank temperature*. Heating may now charge the heating part up to it (70 °C unless you changed it).
    - Automations or templates that read the `dhw_split` attribute need changing. The attribute is gone.

Basis: `store_as_two_tanks` gives `tank_in_tank` for that type and `unasked`, which raises the notice, for the others (re-run). v11.3.5 loads the migrated entry, since only the minor version rose, and plans two tanks of 265 L for a 530 L store (re-run). Sensors: `tank_memory.store_probes`. Maximum: the help text of `dhw_setpoint`. The savings bullet moves to "Changed behaviour" as it stands.
Carry: #3394

**Note: notes: N15. False or too wide.**
- "Two repair notices that could appear empty ...": v11.3.5 had text for both; they were empty only inside this cycle (`2e7b837081`). Put: "The repair notices about the floor return temperature and a shared return sensor are replaced by the Set-up check, and old ones are cleared." With P1 repaired, add: "The notice that a floor is piped straight to the tank is gone too."
- Debug button: Home Assistant applies the default when an entity is first registered (not run). Put "is enabled by default on new installations; on an existing one, enable it yourself."
- Zone groups "computed exactly": put "their rooms and floors are computed exactly over each plan step"; the pump's split over the circuits is still stepped.
- Wood fuel and statistics are two things, each narrower: "The what-if simulation counts a planned wood burn by how much of each step it covers. The savings backfill for scenarios ignores implausible long-term statistics."
- "paid more on cold days than on v11.2.0": no measurement against v11.2.0 is in the tree. Name one, or begin "Combi houses without a circuit around the mixing valve cost less to run on cold days:".
Carry: #3394

**Note: notes: N16. The savings figures** follow from the table at `6f79c7c950`, but were measured at `948da55b12`; 36 package files have changed since. The notes do not say that it is one simulated house. Put "in a simulated house, over four days," or measure again at the release.
Carry: #3394

**Note: notes: N17. Noticeable and missing.**
- "Combi tanks: hot water cost and energy are counted by what charging the hot water used, so they grow differently than before."
- "The hot water setpoint advisor is not shown for combi tanks."
- "New optional question: is an electric heater on the heat pump's power meter? The Set-up check needs it to judge the pump's power."
- "The Set-up check also runs at every start, so a notice can come right after the update."
Carry: #3394

### What depends on the small pull request after #5033

- `NOTES-v12.md`: the line list needs its number, or the stamp refuses. "corrects sentences in the README" goes from the records line if the three README lines move there. The disinfection bullet and all nine savings figures, if the hold of combined tanks changes.
- `HANDOVER.md`: `updated-for:`.
- `RULINGS.md`: "the sweep has 55 cases since #5031", if it adds one.
- The objective record: regret, operation and generality, which F1 would copy from the old tree.
- The three README lines are right for `e8abc421c1`: it enables the debug button and its README still counts it as disabled.

## 3. Unfinished things that read as finished

N4, N7, N8 and N12. Also the rehearsal's `RESULT.md`: it says R12-TEXT-tests-readme has "neither branch nor commit", but `handoff/r12-text-tests-readme` (`774b040d771f`) exists, unmerged. The plan table has it as in-progress and R12-TEXT-comments-tests as not-started, so neither reads as finished there.
Carry: #3394

## 4. People, paths, private places

No machine path, e-mail address, gendered pronoun or tool attribution in the added lines (searched). No opinion of a person found. Private places: N3 and N5.

## 5. finish.sh

Practice remote with #5031 and #5033 merged locally; their joined tree equals `e8abc421c1`. Never with `--push`.

| run | exit | reading |
|---|---|---|
| `records`, clean | 0 | every check ok; rows for #5031, #5033 and the records |
| `tag`, clean | 1 | as intended: waits for main's green run, every other rule passes |
| later merge that breaks the import of `optimizer.py` | 1 | stopped by objective, class_ratchet and scopes; still "the rehearsed tree" |
| later merge with a doubled cooling rate | **0** | F1 |
| `--records 5031` | **0** | F2 |
| bare placeholder and a wrong merge SHA in a row, `QUICK=1` | 1, for QUICK only | row put right by the script; placeholder not seen (F3) |

The generated part of the clean run is delivery rows, roster, four state documents, `updated-for:` and the objective record. I read the script and its log for it, not every generated line.

## 6. Checks at the head

| check | rc |
|---|---|
| `policy_lint.mjs` (0 errors, 58 files) | 0 |
| `policy_lint.mjs --budgets` | 0 |
| `brief_lint.mjs` | 0 |
| `rules_sync.mjs --check` | 0 |
| `doc_claims.py` (493 checks) | 0 |
| `entities.py` (3498 checks) | 0 |
| `check-wave-script.mjs` (339 passed) | 0 |
| `check_scopes.py --repo . --ref HEAD` | 0 |
| `codeowners_gap.py --check` | 0 |

A first run of `entities.py` stopped on an import path I had not set; the row is the second run. The red history of the commits was not read here. `REGISTER-r12.json` and `rotation.json` were searched for private data and passed `check_scopes.py`, but were not read line by line. Mutation proof, claim files and golden fixtures do not apply: no production line or fixture moves.
