Fix review: blocked f276fe5af57a3b802e1c0808fd1bd6635d8e1c7c mutation-vacuous: M9_rows_unfiltered_lo M11_editable_exists_guard M12_rows_exists_guard

bus-nonce: 84b63b84ffc3da6ba66a66e7acbbde1b

## Block

Round 1 (first review; no earlier reviewed head). Three hand mutants on lines this diff adds to `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (`openMenu`) survive `node tests/card.mjs` at the head, and the body's `## Unpinned sites` reads `none`:

- `M9_rows_unfiltered_lo`: `members.filter((m) => runs[m] && runs[m].end > lo)` to `members.filter((m) => runs[m])`: SURVIVED, rc 0. This state can occur: `lo` is `editFloor()`, `SlotModel.snap(Date.now(), PLAN_STEP_MS)`, read when the press happens, while `.slot-hit` members are laid out at the last render. A press on a shared target after a 15-minute step boundary has passed one member's end, with no render in between, gets a remove row for a slot that is already in the past when the filter is gone. The singleton paths refuse that same state (`editable`, and Delete's `run.end > lo`), so the filter is behaviour, not decoration. To kill it: advance `Date.now` past a member's end between render and the press, then check that the chooser leaves that member out.
- `M11_editable_exists_guard`: `index >= 0 && !!runs[index] && runs[index].end > lo` with the `!!runs[index] &&` removed: SURVIVED.
- `M12_rows_exists_guard`: `runs[m] && runs[m].end > lo` to `runs[m].end > lo`: SURVIVED.
  M11 and M12 guard against a member index that is stale for the current draft. Pin each one with a check, or answer it with a survivor_triage that names why the state cannot occur. Deleting a guard is also acceptable.

Also correct in the body: `## Head` gives the null control's base arm as `route_mismatch=309`, but the table and my re-run both read 423 (228 / 195 / 0).

## Findings

none beyond the block.

## Evidence

- RESULT head: `f276fe5af57a3b802e1c0808fd1bd6635d8e1c7c` (`ev/HEAD.txt`). The body's head is the same. Merge base is `0dca3ae40a2b4215429fef610fdf3c5f73770c04`.
- RESULT CI: `merge_train.py classify f276fe5a... --pr 4169`: `GREEN f276fe5af57a3b802e1c0808fd1bd6635d8e1c7c pending: none red: none` (`ev/classify.txt`). It needed no waiting. The packet's `tests / nightly-status` failure is not in the `owed-reds` set, so it has no `## Red checks` entry.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` exits 0. `LEDGER-MERGE: resolved tests/closures.json` (`ev/merge_tree.txt`).
- RESULT VERSION / manifest / RELEASE_NOTES / golden claim files: untouched in the three-dot diff.
- RESULT finder's harness `m1_slots.mjs` (`THEMES=light MOTION=reduce VPS=375`, pre-installed Playwright, `plan_view.py` payload), run from a `git archive` of each end. Base 0dca3ae4: `slot_targets=492 slot_under_floor=45 slot_wcag_fail=0 slot_min_px=41`. Head: `447 / 0 / 0 / n/a`. Both match the body (`ev/finder-*.txt`). The body measured from base `78efa66b59`. Between that commit and 0dca3ae4 the card changes by 5 lines, and the base figures are identical at both.
- RESULT null control `r11_slot_floor_null.mjs`. Base: `under_floor=45 foreign_cover=0 route_mismatch=423 (228/195/0)`. Base+option2: `0 / 96 / 423`. Head: `0 / 0 / 0`, with `targets=447 presses=1341 handles=984`. Every arm reads `probe_threw=0` and matches the body table (`ev/null-*.txt`). The `perturb` arm was not re-run.
- RESULT `node tests/card.mjs` at the head: `ALL CARD CHECKS PASSED` (`ev/card_head.txt`).
- RESULT reviewer's hand mutants (`ev/mutant_driver.py`, one `git archive` copy per mutant, `ev/mutants.txt`). KILLED: M1 openMenu ignores members (the fix's own revert: `FAIL a tap in a slot target's margin offers to remove that slot`, and the right-click one), M2 group Delete removes, M3 no merge (`FAIL a crowded lane draws one shared target carrying its members`, `slotHitGroups 375 coarse`), M4 drag takes the first member, M5b joins across the larger gap (`FAIL slotHitGroups 375 coarse: members [[0],[1,2],[3],[4]]`, mirrored), M6 restoreFocus by index only, M7 row pick ignored, M8 drag takes the farthest member, M10 shared label as a singleton. M5 (`<=` to `>`) is killed only by a TypeError (q = -1). M5b is the variant that fails for the stated reason. SURVIVED: M9, M11, M12 (see Block).
- RESULT vacuous_probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`. It reads Python sites only (`ev/vacuous_probe.txt`). The hand mutants above stand in for the JavaScript sites.
- RESULT D12 matrix: `laneSpecs()` returns only `dhw` and `space`, so the editor reaches only those two channels. The matrix covers dhw dense/absent, space dense, wood present/absent, what_if off, a run next to a locked run, a run between two locked runs, and en/sv/de. Its cited checks are in the head's `tests/card.mjs`, which passes. No reachable row is missing.
- RESULT architecture: the body cites `dS +0.0000 NULL`, and CI `arch-score` is green. Not re-derived.
