# R13-CARD-DRAWINGS state, 2027-01-02T01:37:12Z

INCOMPLETE. Head of handoff-wip/r13-card-drawings: 2d0e3b02a92ec666ae497aead9d62472d0cfe483 (previous reviewed head 8946bc1f8b439870631d4e598b52e3d29f9cfa51).

## In the head
- Finding 1 (returns on one run): fixed. Zone-group matrix: no overlap between pipes with no end in common; test "no two pipes with no end in common are drawn on each other". 86 of 3800 cells keep an overlap between consecutive segments of one supply run, as on main.
- Finding 2 (phone width): fixed. Test "on a phone every box fits the canvas and every row stays whole inside its box" (259, 299, 327 px, six languages).
- Finding 3 (editor by finger): editor keeps the authored 200 columns on a narrow canvas; reach.mjs at 390 and 820 px reads the same as main in six languages (2 of 8 at 390, as on main).
- Finding 4 (window-only resize): card observes document.documentElement; test "only the window changes width" (red without the line, green with it). An earlier state listed this as done at 39abedb648d02635d69bdfd235d84b17e5f53b6e, where the edit had not been applied.
- Finding 5 (surviving lines): page-level tests added in tests/card.mjs; two of the three process-view lines removed (no invariant or crossing count moved), the third is caught by the overlap test.
- Crossings over 1536 zone-group cells: 3894 on base, 4146 before the tee orders were removed. 992 floor cells were identical then.

## Checks
- A cut copy of tests/card.mjs (helpers plus the new block) passed on the head's files. The last full tests/card.mjs run had only three failures, all in the new block, fixed since. A full run at this head is NOT done.
- Gate, closures, drift, structure, archscore, mutation table: last run at 8946bc1f8b; NOT re-run at this head.

## Left
1. Full tests/card.mjs at the head (plan_view.py first; PYTHONPATH=tests/hastub:custom_components:tests, venv on PATH).
2. Mutation proof for finding 5: script mm.py in the fix folder; its first run proved nothing (venv missing from PATH, every mutant failed on import). Re-run with the venv on PATH and the cut test file from mk.py.
3. tests/card_browser.mjs (reviewer: "P9 grid: every target clears 24 px" red at 8946bc1f8b with their mutants; check at head).
4. card_drift claims (re-check card_claimed_drift.txt), structure.py, closure.py no-copies, archscore diff, mutation_table --scope changed --max 0, scoped gate.
5. Repeat matrix.py/matrix.mjs and col.py/col.mjs at the head.
6. docs/dashboard-card.md: the sentence on the editor scrolling sideways needs the editor's narrow-canvas columns.
7. BODY.md (say that whichever of this and the assistant removal lands second redraws setup-light.png, setup-dark.png and their docs/img/card/pages.json entries), RESULT.md with "Fix done:" line, TITLE.txt.
8. Tell the reviewer the head.

## Next command
cd /srv/ci/fix/cd && export PATH=/srv/ci/venv-ci/bin:$PATH && bash rc.sh
