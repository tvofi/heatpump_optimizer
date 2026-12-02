Fix review: merge 9635d11910cdcc82703a7fb99d0bb2844fe9e277

bus-nonce: 50f1ba7e0f784e7bb47984aa0bd9f2d2
pending-ci: gate

## Scope

Round 5: a delta review over the reviewed head `ebcf9e0d1a15299d997ed2492b03b2299c37fe9e`, which had a `merge` verdict with no open finding. From the fourth round a re-cut is owed (fix-review.md). This round's delta is a merge of main and not a repair, so there is no open review finding to re-cut against. I say so here so the orchestrator can weigh it.

The delta is the one merge commit `9635d11910`, which merges origin/main `45adde4a60` into `ebcf9e0d1a`. `review_carry.py ebcf9e0d1a 9635d11910` prints `FRESH-REVIEW` ("not the automatic merge of its parents"), so the earlier verdict does not carry, and the merge's resolution is what I reviewed. `git show --remerge-diff 9635d11910` (ev/remerge.diff) shows two hand-resolved conflicts. Both are unions, as the body's `## Head` states:
- `custom_components/heatpump_optimizer/draw_range.py`: both of these are kept:
  - the branch's `ORIGIN_SWEEP`/`SOURCE_*`/`SWEEP_GAP_MIN` and main's `WINDOW_COLUMNS`;
  - in `diagnostics_view`, the branch's `view["last_sweep"]` and main's `map_rows`/`window_rows`.
- `docs/configuration.md`: keeps the branch's measurement-experiment row and main's debug-collection row (main's own old experiment row is dropped).

Widening check (step 12): this is the only production text the resolution writes. Main's other production changes in the delta are `debugger.py`, `diagnostics.py`, `store.py`, `strings.json`, the translations, the card and `manifest.json`. None of their added or removed lines names the sweep, `sysid`, `draw_range`, the ceiling or the experiment (grep count 0). The branch does not change `MAP_COLUMNS` or the window sample shape that main's `map_rows`/`window_rows` serialise. No reviewed code is put at non-obvious risk, so the scope does not widen.

## Findings

- Note: figure-stale: the body's `## Mutation proof` and `## Figures` still run part B as a `tests/features.py` block (`features_block.py ... "# --- R10-DRAW-MAP-EVIDENCE part B (design" 'R.section("Room history and the identifiability report")'`, `ALL 74 FEATURES BLOCK PASSED`). At this head the part B block opens at `tests/features_surface.py:659`, and that command exits 1 with `ValueError: substring not found` (ev/body_block_cmd_at_head.out). The mutants it names still fail the named checks, re-run against `tests/features_surface.py` (Evidence), so the proof holds; only the stated command and count are out of date. Carry: dismissed: body paperwork, the author's to restate at the next body edit; no code is owed

## Evidence

- Head reviewed: `9635d11910cdcc82703a7fb99d0bb2844fe9e277` (ev/HEAD.txt). It is the PR's `head.sha` from the API and the SHA the body's `## Head` names.
- `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- `git merge-tree --write-tree origin/main 9635d11910` exits 0 (ev/merge_tree.out).
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json` and `RELEASE_NOTES.md` are untouched against origin/main.
- The merge commit's message carries no Claude or Co-Authored-By trailer.
- Mutation (step 1), each mutant in its own copy of the tree with the whole `PYTHONPATH=tests/hastub python3 tests/features_surface.py` run (unmutated: `ALL 125 FEATURE CHECKS (surface) PASSED`, ev/features_surface.out); each diff is in ev/mut_*.diff:
  - Carry 8's null, `draw_range.fold`'s `elif not sweep:` changed to `else:`: exit 1, `5 of 125` failed. These are the five the body names: the routing invariant, the band-top-as-ceiling rule, the flag-is-the-interval's check, the where-the-draws-went check, and `null: the window after the sweep night holds only its plan intervals` (ev/mut_fold_else.out).
  - `armable`'s `and not probe_missed` dropped: exit 1, `3 of 125` failed. These are the body's three: both `[CE] 2's precondition` checks and `a press after the fit armed tries the probe first again` (ev/mut_armable_missed.out).
  - `arm`'s clear `self.probe_missed and kind != KIND_FIT` changed to `self.probe_missed`: exit 1, `a press after the fit armed tries the probe first again` (ev/mut_arm_clear.out).
  - The resolution's own line, `diagnostics_view`'s `view["last_sweep"] = sweep_yield(draw)` replaced by `pass`: exit 1, `KeyError: 'last_sweep'` at the `diagnostics_view(...)["last_sweep"] == _sw_yield` check (ev/mut_last_sweep_drop.out). The branch's half of the union is pinned.
  - The `OSError: disk full` traceback in each output is a check's own planted error, printed by the unmutated run too.
- Main's half of the union (`map_rows`/`window_rows`): `PYTHONPATH=tests/hastub python3 tests/debug_collect.py` at the head prints `ALL 194 DEBUG COLLECT CHECKS PASSED` (ev/debug_collect.out).
- Ratchets at the head:
  - `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`, exit 0 (ev/structure.out).
  - `python3 dev/audit/harnesses/features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))` (ev/freeze.out).
  - The merge resolves no `*_budgets.json` by hand: `--remerge-diff` lists only `draw_range.py` and `docs/configuration.md`.
- CI: `merge_train.py classify 9635d11910cdcc82703a7fb99d0bb2844fe9e277 --pr 3933` (ev/classify.log): every run, at least 60 s apart, from 17:43 to 18:10 UTC printed `WAIT 9635d11910cdcc82703a7fb99d0bb2844fe9e277 pending: gate red: none`. At 18:10 UTC, `tests / closures`, `tests / coverage` and `tests / mutation` were still running. The one concluded red is `budget-raise-gate / budget-raise-gate`, which awaits the raise's approving review. The body's `## Red checks` answers it as red by construction, and classify does not count it as a gate red. Hence `pending-ci: gate`: the relay posts this verdict only once CI at this head is GREEN.
- The review packet's refusal, `introduced-red: unreadable: ... instrument-self-tests ... in_progress`, was rendered while that check was still running; classify decides.
- I did not re-derive the body's other figures: the archscore dS lines, the budget arithmetic in `## Raise justification`, `m5_tankfall`/`draw_map_sweep` outputs, the closure `MODE: SCOPED` line. They were verified at earlier heads, and this delta (a clean union plus main's code) does not move them; CI's `arch-score` and `budget-raise-gate` grade them at this head.
