Fix review: merge b34de3c391bed1a0d4346e692df5e929a2411766

bus-nonce: cd597196ab225da03de9733995351c95

## Review

Round 2, a delta over the reviewed head f276fe5af57a3b802e1c0808fd1bd6635d8e1c7c. The delta adds 84 lines to `tests/card.mjs` and changes no other file. It touches no production code, so the scope does not widen (fix-review.md step 12). The previous verdict's block named three mutants. Each is now killed by a check this delta adds, and each check fails for the reason the fix states.

## Findings

- Note: figure: the body paragraph on the red repair for code-scanning alert 73 still gives the base arm as `route_mismatch=309`. The body's own table, the previous reviewer's re-run and this PR's null control all read 423 (228 / 195 / 0) at the base. The body admits the figure is still owed by the fixer. It is paperwork, so it does not block (C5). Carry: dismissed: body paperwork, correct before merge; no code, test or harness is affected

## Evidence

- RESULT head: `b34de3c391bed1a0d4346e692df5e929a2411766` (`ev/HEAD.txt`). The PR's live head, read over the REST API, is the same commit, and the state is open.
- RESULT CI: `merge_train.py classify b34de3c391bed1a0d4346e692df5e929a2411766 --pr 4169` prints `GREEN b34de3c391bed1a0d4346e692df5e929a2411766 pending: none red: none` and exits 0 (`ev/classify.txt`). No red is in the `owed-reds` set, so no `## Red checks` answer is owed.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` exits 0 with `LEDGER-MERGE: resolved tests/closures.json` (`ev/merge_tree.txt`).
- RESULT delta: `git diff f276fe5a..b34de3c391bed1a0d4346e692df5e929a2411766` touches only `tests/card.mjs`, with 84 insertions (`ev/delta.diff`). VERSION, the manifest, RELEASE_NOTES.md and both golden claim files are untouched in the three-dot diff.
- RESULT the head `node tests/card.mjs`, run from a `git archive` copy after `tests/plan_view.py`, prints `ALL CARD CHECKS PASSED` and exits 0 (`ev/card_head.txt`).
- RESULT M9_rows_unfiltered_lo: `members.filter((m) => runs[m] && runs[m].end > lo)` changed to `members.filter((m) => runs[m])` is KILLED. The run fails on `a member whose end passed between render and the press is left out of the chooser` and on nothing else (`ev/card_M9.txt`). That is the stated reason: the edit floor moves between the render and the press.
- RESULT M11_editable_exists_guard: `!!runs[index] &&` removed is KILLED. The run fails on `a member index the draft no longer holds is left out of the chooser` with `TypeError: Cannot read properties of undefined (reading 'end')` (`ev/card_M11.txt`). That is the stated reason: the stale index must not throw.
- RESULT M12_rows_exists_guard: `runs[m] && runs[m].end > lo` changed to `runs[m].end > lo` is KILLED by the same check with the same TypeError (`ev/card_M12.txt`).
- RESULT the previous verdict's killed mutants (M1-M8 and M10, the fix's own revert among them) were killed by tests outside this delta. The delta changes no production line or existing test, so they stay killed.
- RESULT vacuous_probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- RESULT kernels: the delta holds no `custom_components/` line and no solver path, so there was no `--kernels` re-run.
- RESULT not re-taken in this round, because the delta cannot move them: the finder's harness `m1_slots.mjs`, the null control `r11_slot_floor_null.mjs`, the D12 matrix and the arch score. The previous verdict's figures for these stand at an identical production tree.
- RESULT roles: `git diff merge-base...origin/main -- dev/governance/roles/` is empty, so the contract read is current.
