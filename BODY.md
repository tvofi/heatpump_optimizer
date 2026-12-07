R11-REINTAKE-card-slot-floor (D4-criteria F1, round-11 D4-s1 M1): at 375 px the plan editor drew 45 slot targets under the floor, every one the hot-water slot boxed in between two neighbours' inks (handoff-wip ff2ba28d, BLOCKED.md). Built to the approved design, design/r11-reintake-card-slot-floor at `1d44d8e64aca9b119e1d0cc3537ef66a3887fa15` (design-verdict/r11-reintake-card-slot-floor: `Design review: approve 1d44d8e6`): neither ink invariant yields and F1 does not yield; a run whose exclusive span is under the floor shares one target with its nearer free neighbour.

What it does. `slotHitGroups` (new, pure, `heatpump-optimizer-card.js`) lays the lane out with `slotHitExtents` (unchanged body; it now reads its order from `shownByX`) and, one merge per layout, joins the free target furthest under `minTarget - 1e-6` that has a free neighbour to that neighbour across the smaller ink gap (ties left), then lays out again; a locked run never joins. The renderer emits one `.slot-hit` per target at its first member, `data-members` only for two or more runs (a singleton's markup is unchanged), with the group label `slots.group_aria`. Every press resolves the pressed element through `targetMembers` (`data-members`, else `data-index`, else `null` for a lane): tap-release and right-click pass it to `openMenu`, which lists one time-labelled remove row per member on a shared target (`menu.remove_slot_at_dhw` / `menu.remove_slot_at_space`, en/sv/de) and the old single Remove on a singleton; Enter/Space opens the same chooser; Delete on a shared target opens it with focus and removes nothing, on a singleton removes as before; a drag on a shared target takes the member whose ink is nearest the press; `restoreFocus` matches members. `tests/card_browser.mjs`'s "no slot target covers another slot's ink" reads a target's own runs. Times in the label and rows use the card's `whyClock`, not two new local formatters.

Alternatives (the design's, re-read here): overlapping foreign ink (BLOCKED options 1 and 2) makes a press on visible ink act on another slot, which `option2` below measures as 96 foreign covers; a lane-scale change is a view-module change with a second owner; merging every under-floor target per pass puts a chooser on slots that clear F1 (the `batch_merge` mutant, {D,E} on the 375 geometry).

## Head

`a59441d75d3a10a04e20251ad86bc256d670d8cf` on handoff head `4155d5338ec76c5427484967a5321ced5b395372` (merge base `0dca3ae40a2b4215429fef610fdf3c5f73770c04`), written 2026-12-07 (UTC) with `origin/main` at `578ebe43c3ae3fdf1151e2404b1c6bec9457598f`.

Red repair for code-scanning alert 73 (`js/indirect-command-line-injection`, `dev/audit/harnesses/r11_slot_floor_null.mjs:42`): the null-control harness extracted a ref's tree through `sh -c 'git archive "$1" | tar -x -C "$2"'`. The ref now resolves to a commit id by `git rev-parse --verify --end-of-options <ref>^{commit}`, and `git archive -o` and `tar -x -f` run as argv arrays with no shell; only the harness changes, no test or production line. Run before and after over the same `HPO_PLANDATA` payload at `VPS=375 THEMES=light MOTION=reduce`: the RESULT lines are byte-identical at the base arm (`under_floor=45`, `route_mismatch=309`) and the head arm (`under_floor=0`, `route_mismatch=0`, `handles_outside=0` of 984). A ref beginning `--` is refused at `rev-parse`.

Previous head: `4155d5338ec76c5427484967a5321ced5b395372` on PR head `b7ed4a6a90e8b4760780046abaa0e52bc7a35634` (merge base `0dca3ae40a2b4215429fef610fdf3c5f73770c04`), written 2026-12-07 (UTC) with `origin/main` at `578ebe43c3ae3fdf1151e2404b1c6bec9457598f`; `git merge-tree --write-tree origin/main HEAD` exits 0, no conflict, so no merge of `origin/main`.

Red repair for `governance / wave-script` (run 47716550965): the agreement step refused `UNREGISTERED "slot-hit" in tests/card.mjs, tests/card_browser.mjs`, because the read-only-chart check added here wrote a second copy of the `/slot-hit/` grammar `tests/card_browser.mjs` already held. Both files read one concept, the card's editable-slot target class, and both import `tests/card_rig.mjs`; that module now holds the grammar once as `namesSlotTarget()`, and both call sites call it (same regex, same strings, no behaviour change; no production line). `node tools/policy/agreement.mjs --only discovery`: `unregistered=1` at `b7ed4a6a`, `AGREEMENT ok` at this head. `node tests/card.mjs` (payload from `PYTHONPATH=tests/hastub python3 tests/plan_view.py`): `ALL CARD CHECKS PASSED`. Mutant `namesSlotTarget` returns `true`: `FAIL  a read-only chart (what_if off) draws no target, shared or not`, KILLED, reverted byte-identical. The earlier head's figures, mutation proof and matrix below are unchanged by this commit, which touches only test files.

## Mutation proof

The diff is JavaScript, which `mutant_run.py --diff` does not draw (it mutates added Python lines), so every site is a hand mutant: `python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'env HPO_PLANDATA=<plan_view.py payload> PYTHONPATH=tests/hastub node tests/card.mjs'` at the commits named below, one `git archive` copy per mutant, `SURVIVED NULL` first (the unmutated head green). Each line is `name: the edit` and the check that went red.

19 of 19 KILLED, `SURVIVED NULL` first. The first fifteen ran at `03a385dba0` (the run stopped at the host's 30-minute background limit after them), the last four at `03a385dba0` again; this head adds one test-only commit after it (`deb2e8f1c7`, the Enter check in `tests/card.mjs`). Every mutant edits a line this diff added.

- `nearer_gap_flipped` (`gapL <= gapR` to `gapL > gapR`): KILLED, `FAIL slotHitGroups 375 coarse: members [[0],[1,2],[3],[4]]`.
- `first_under_not_most_deficient` (the smallest-width pick dropped): KILLED, `FAIL slotHitGroups 375 coarse mirrored: members [[0],[1],[2,3],[4]]`.
- `tolerance_dropped` (`minTarget - 1e-6` to `minTarget`): KILLED, the mirrored membership check.
- `no_free_neighbour_guard_dropped`: KILLED, `FAIL slotHitGroups boxed_in, runs 0 and 2 locked: members [[0],[1],[2]]`.
- `locked_may_join` (`joins` without `items[p].free`): KILLED, the locked-run membership checks.
- `batch_merge` (every under-floor target merged in one pass): KILLED, `FAIL slotHitGroups 375 coarse: members [[0],[1,2],[3],[4]]` ({D,E}).
- `members_on_singletons` (`members.length > 1` to `> 0`): KILLED, `FAIL at the recorded floor no target carries data-members (singleton markup)`.
- `openMenu_ignores_members` (the `indexAt` line restored, the fix's own revert): KILLED, `FAIL a tap in a slot target's margin offers to remove that slot`.
- `context_drops_members`: KILLED, `FAIL a right-click in a slot target's margin offers to remove that slot`.
- `tap_drops_members`: KILLED, `FAIL a tap in a slot target's margin offers to remove that slot`.
- `group_delete_removes` (the base's `if (wantsRemove) {` restored): KILLED, `FAIL Delete on a shared target removes nothing`.
- `enter_drops_members`: KILLED, `FAIL and opens the member chooser`.
- `restoreFocus_index_only` (the base's `data-index` match restored): KILLED, `FAIL restoring focus to a non-first member lands on its shared target`.
- `row_pick_ignored` (a row's `data-index` ignored): KILLED, `FAIL choosing a member's row removes that member and no other`.
- `drag_takes_first_member`: KILLED, `FAIL dragging a shared target moves the member under the press, not its first`.
- `group_rows_dropped`: KILLED, the member-chooser row checks.
- `group_label_singleton`: KILLED, `FAIL whose spoken label offers the choice`.
- `tie_left_to_right` (`<=` to `<` on the gap tie): KILLED, `FAIL slotHitGroups boxed_in: members [[0,1],[2]]` (its middle run's two ink gaps are equal, 10 units each).
- `tie_leftmost_to_rightmost` (`<` to `<=` on the width tie): KILLED by the `slotHitGroups` membership checks.

`--probe` reads every one of these kills as `VACUOUS rule B` and is not the proof here: its inert edit appends `# mutant_run vacuity probe: an inert edit`, a Python comment, which is a syntax error at the end of a JavaScript file, so `tests/card.mjs` fails on it for that reason (friction below). The JavaScript inert edit is the control instead: the head's tree with `// inert edit: a JavaScript comment line appended` appended to `heatpump-optimizer-card.js`, `tests/card.mjs` run in a `git archive` copy: `ALL CARD CHECKS PASSED`, rc 0.

Failing first: the new checks of `8d04f98980` run against the merge base's card (the base tree with only `tests/card.mjs` replaced): `FAIL a tap in a slot target's margin offers to remove that slot`, `FAIL a right-click in a slot target's margin offers to remove that slot`, `FAIL a right-click on a shared target lists one remove row per member`, `FAIL Delete on a shared target removes nothing`, `FAIL and opens the member chooser`, `FAIL a crowded lane draws one shared target carrying its members`, then `ReferenceError: slotHitGroups is not defined` at the membership block.

## Null control

Four arms of one probe, `dev/audit/harnesses/r11_slot_floor_null.mjs` (this PR), over every state, language and pointer `m1_browser.mjs` draws at `VPS=375` (`THEMES=light MOTION=reduce`, 270 renders each), the design's null control. Per `.slot-hit`: (a) `under_floor`, a border box under 23.95 px or 43.95 px coarse, as `m1_slots.mjs` counts; (b) `foreign_cover`, an ink in the target's lane it overlaps that is not one of its runs; (c) `route_mismatch`, a tap, right-click or Delete dispatched on the target at its centre whose remove rows are not its runs, that removes on a shared target, or that does not remove a singleton on Delete.

| arm | under_floor | foreign_cover | route_mismatch (tap / right-click / Delete) | targets | presses |
|---|---|---|---|---|---|
| base `78efa66b59` | 45 | 0 | 423 (228 / 195 / 0) | 492 | 1476 |
| base + `perturb` (m1_slots PERTURB=1, overlap kept) | 0 | 45 | 423 (228 / 195 / 0) | 492 | 1476 |
| base + `option2` (under-floor target grown over neighbours' ink) | 0 | 96 | 423 (228 / 195 / 0) | 492 | 1476 |
| head `22a8ec0c6a` (production and harness unchanged since) | 0 | 0 | 0 | 447 | 1341 |

The base fails (a); a metric-only widening (arms 2 and 3) passes (a) and fails (b) and (c); the design passes all three. The route column at the base is the defect the design names beside the floor: a press at a target's centre off its ink re-resolved by time and offered Add. 492 - 447 = 45: each under-floor cell became one shared target of two runs. `probe_threw=0` in every arm.

Unconfigured keys behave as before: with no target under the floor the markup carries no `data-members` (`at the recorded floor no target carries data-members (singleton markup)`), and the card goldens are byte-identical: `tests/card_drift.mjs` in the scoped gate, `GOLDEN_MODE=drift` against the merge base, rc 0; neither claim file is touched (`git diff 78efa66b59...HEAD -- tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt` is empty).

## Combination matrix

The design's matrix (D12 axes the change reaches: DHW, the space channel, secondary heat's wood lane, the what-if editor, locked runs, language); each row's test at the head.

| row | behaviour | test |
|---|---|---|
| DHW configured, dense dhw lane | {B,C} shared, every target at the floor; tap, right-click, Enter, Delete open the member chooser | `slotHitGroups 375 coarse: members [[0],[1,2],[3],[4]]`, `... every target reaches the 44.5 px floor`, the mirror `[[0],[1],[2,3],[4]]`; `a right-click on a shared target lists one remove row per member`, `a tap on a shared target lists one remove row per member`, `Enter on a shared target opens the same member chooser`, `Delete on a shared target removes nothing`, `and opens the member chooser`, `with focus on its first row`; browser: the head arm above (45 cells, 0 / 0 / 0) |
| DHW absent (dhw lane empty) | no targets | `slotHitGroups: an empty lane has no targets` |
| space lane dense | the same pass on the heating channel, its own sentence | `the heating lane shares a target the same way when crowded`, `and its chooser reads the heating-slot sentence per member` |
| secondary heat (wood lane) present / absent | ink only, no `.slot-hit`; the diff changes no wood-lane line | `Wood lane renders one detected slot`, `laneSpecs length stays 2 with a Wood display lane`; the `wood_whatif` state in all four arms |
| `what_if` off | no targets | `a read-only chart (what_if off) draws no target, shared or not`, `slotHitGroups: a lane with nothing editable shares no target` |
| next to a locked run | merges to the free side only | `slotHitGroups boxed_in, run 0 locked: members [[0],[1,2]]`, `... no target covers a non-member's ink` |
| between two locked runs | residual under the floor, reported at its width | `slotHitGroups boxed in by locked runs: the residual target stays at 23 units` |
| language en / sv / de | rows and group label translated | `every card language is key-for-key with en and keeps en's placeholders` (covers the three new keys) |
| buffer, mixing valve, emitters, zones, cooling, optional sensors | unreachable: the editor reads only the two channels' runs (`laneSpecs`) | none (stated) |

## Figures

- The finder's harness at both ends (`dev/audit/rounds/round11/D4/s1/m1_slots.mjs`, `THEMES=light MOTION=reduce VPS=375`, `PW` the pre-installed Playwright, `HPO_PLANDATA` from `PYTHONPATH=tests/hastub python3 tests/plan_view.py`), run from a `git archive` of each SHA: base `78efa66b59` `slot_targets=492`, `slot_under_floor=45`, `slot_wcag_fail=0`, `slot_min_px=41`; head `22a8ec0c6a` `slot_targets=447`, `slot_under_floor=0`, `slot_wcag_fail=0`, `slot_min_px=n/a`: `node dev/audit/rounds/round11/D4/s1/m1_slots.mjs`.
- The four arms above: `node dev/audit/harnesses/r11_slot_floor_null.mjs <ref> [perturb|option2]`.
- Resize handles (the design's `.slot-handle` carry), counted by the same probe at both ends: `handles=984`, `handles_outside=0` at the base and the head: every `.slot-handle` lies wholly inside the target of its run and carries no tabindex or role, so it is a sub-region of that target, not a target of its own: `node dev/audit/harnesses/r11_slot_floor_null.mjs <ref>`.
- The spike geometry (BLOCKED.md's 375 coarse lane: plot 77.76 to 870.1 units, floor 44.5 px at 321 px / 900 units): base widths 44.50, 44.50, 41.04, 44.33, 44.50 px; head targets {A} 44.50, {B,C} 44.50, {D} 44.50, {E} 44.50 px, as the design's spike; pinned by the `slotHitGroups 375 coarse` checks in `node tests/card.mjs`.
- The scoped gate: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` prints `MODE: SCOPED -- 9 script(s) run, 31 scoped out.`; `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh`: every script `scope.run` names passed, `tests/arch_score_head.py`, `tests/plan_view.py`, `tests/card.mjs`, `tests/card_drift.mjs`, `tests/features.py` (`ok` in the gate run), `tests/entities.py`, `tests/deployment_shape.py`, `tests/doc_claims.py`, `tests/harness_headers.py` (`ALL 112 HARNESS HEADER CHECKS PASSED`) and the always-run `tests/layout.py`, `tests/env_drift.py --claims-only`, `tests/closure.py selftest`, each rc 0 (the last five run alone after the gate run stopped at the host's 30-minute background limit); `node tests/card.mjs` at this head: `ALL CARD CHECKS PASSED`.
- The ratchet: `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`.
- CI prediction: `python3 tools/pr/ci_predict.py` predicted one `tests / closures` `INERT READS` entry for the new harness; `--apply-inert` wrote it (`45b031b068`), and the re-run prints `CI PREDICT: no closures, fast, governance or instrument red predicted against 78efa66b59fe`.
- Browser lane, indicative: `node tests/card_browser.mjs`: `ALL BROWSER CHECKS PASSED`, rc 0, including `no slot target covers another slot's ink` and `a slot target under the floor is boxed in, not merely clipped on one side`.

## Architecture score

`python3 tools/audit/archscore/score.py --diff 78efa66b59feea611d1b3cb57ff3f090f762a1e4`: `Architecture score: dS +0.0000 NULL`. The first cut read `card_clone_copies 100 -> 104` (inadmissible): a local time formatter copied into `openMenu`, and `slotHitGroups` opening with the same sorted shown-runs walk as `slotHitExtents`. Paid in `7cbf367d96` by sharing what was duplicated: both walks read `shownByX`, and both time sites call the card's existing `whyClock`.

## Red checks

- `code-scanning alert 73 (js/indirect-command-line-injection)`: repaired in `a59441d75d` (`## Head`). A cheaper detector would have caught it: the pattern is a literal `"sh", ["-c"` (or `exec(`) in a tracked `.mjs`/`.js` file, which a grep over the diff finds in well under a second, against CodeQL's leg of the code run after the push (tens of minutes; `tools/pr/local_alerts.py` in `prepr.sh` step 7c only reads alerts CI has already raised). No such local check exists, so process state (a): the process did not exist. Cost test: a diff grep adds about 0.1 s per prepr run; P(recurrence) is low by the measured class frequency, 0 command-line-injection alerts among the 32 on `main` before this one, so one occurrence costs one red-repair seat (about 30 min) against a near-zero standing cost; worth proposing, not built in this seat (a `prepr.sh` change, outside this fix's scope; the root-cause seat runs beside a fix, never inside it). Carry: R11-REINTAKE-card-slot-floor (item local-shell-string-child-process-check)
- `governance / wave-script`: repaired in `4155d5338e` (`## Head`). A cheaper detector exists: `node tools/policy/agreement.mjs --only discovery` refuses the earlier head in 0.24 s locally (10.7 s in CI's full agreement step), and `tools/pr/prepr.sh`'s agreement lane runs it, but a `PREPR_SKIP_CODE=1` run, the scoped run the round's ruling requires, lists the agreement lane among the code-keyed steps it drops. Process state (c): the scoped prepr was followed and did not run the detector. Standing cost of keeping the discovery arm in a scoped run: about 0.3 s per run. Not built in this seat (the countermeasure is a `prepr.sh` change, outside this fix's scope, and the root-cause seat runs beside a fix, never inside it). Carry: R11-REINTAKE-card-slot-floor (item scoped-prepr-drops-agreement-discovery)

## Forward-carry

- Carry 0: built in this PR. `restoreFocus` matches `.slot-hit` on `data-members` as well as `data-index` (`targetMembers`), pinned by `restoring focus to a non-first member lands on its shared target`, which kills the `restoreFocus_index_only` mutant. Carry: dismissed: built and pinned in this PR
- Carry 1: built in this PR. The re-layout compares against `minTarget - 1e-6`, the tolerance `slotHitExtents` uses, pinned by `slotHitGroups 375 coarse mirrored: members [[0],[1],[2,3],[4]]`, which kills the `tolerance_dropped` mutant. Carry: dismissed: built and pinned in this PR
- Carry 2: run at this head. vacuous_probe prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`; it reads Python sites only, so the JavaScript sites are the hand mutants of `## Mutation proof`, every one on an added line. Carry: dismissed: probe run at handoff, no rule line to answer
- Carry 3: measured unreachable at this head. A free run boxed in between two locked runs cannot reach the floor without covering locked ink (the locked-both unit row reports it at 23 units), but no state `m1_browser.mjs` draws produces it: `under_floor=0` over every drawn state (head arm). Whether F1 or the ink rule gives way, should a reachable state appear, stays pending owner confirmation, not decided by this seat. Carry: dismissed: unreachable at this head, F1 against the ink rule pending owner confirmation
- `.slot-handle` rects enumerated at both ends (Figures: `handles_outside=0` of 984): each is a sub-region of its run's target, no tabindex or role; no change. Carry: dismissed: measured closed in this PR, every handle inside its target

## Unpinned sites

none: the 19 hand mutants above all KILLED; the diff adds no Python line for `mutation-autofix` to draw.

## Friction

mutant-probe-inert-edit: contradiction: `tools/audit/seat/mutant_run.py --probe` appends a Python `#` comment as its inert edit (`INERT`), which is a syntax error at the end of a JavaScript file, so every JavaScript mutant's kill reads `VACUOUS rule B` however specific; measured here on `nearer_gap_flipped` and `first_under_not_most_deficient`, and the JavaScript `//` inert control in `## Mutation proof` is green. Carry: dismissed: instrument limitation outside this group's seam; the proof above uses a hand JavaScript inert control instead

## Contribution licence

- [x] I certify the three points of `docs/CONTRIBUTING.md`'s licence section.
Third-party: none

