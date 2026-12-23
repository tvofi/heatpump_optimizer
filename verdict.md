Fix review: merge 4e2da14c11c1deb78d308177fcda84e8c9796d5e
pending-ci: gate

Round 5 of #4867, a delta review from d256b6c3e7f5, the last reviewed head (`merge`, `probe/pre-4867-d256b6c3`). The delta is a merge of wave 1 (#4853 at 27de281a295b) and one commit on a claim file. The last verdict left no block item open. No reason was found to widen the review.

## The resolution

`ev/resolution.diff` is git's own merge against the committed one. Four files were changed by hand; I read every line.

1. **`topology.py`: sound.** Wave 1's side is taken whole; the file is now the same as wave 1's.
2. **`process_plant.py`: sound.** The wood tank part reads `EntryConfig.wood_tank_volume`, the reader wave 1 introduced, and the change's own helper is deleted with its imports. No caller of the helper is left. Both readers return the same litres for 22 stored values (absent, None, 0, text, NaN, infinity, negative and others), in the setup topology and in the plant part alike (`ev/equiv_head.txt`, `ev/equiv_prev.txt`).
3. **`claimed_drift.txt`: sound.** Only this change's two fixtures are claimed. The `direct_flow_carnot` may-drift entry that 4e2da14c restores is the same text as at 733cc7fc7f6e, before wave 1 suspended it.
4. **Mutation ledger: sound.** The one row removed belonged to the deleted helper.

The rest of this change's own diff is the same as at d256b6c3, card and card tests included. Wave 1's card change is the tank toggle on the setup page and the version string; it does not touch the Process view.

## Mutation proof

Each mutant alone, with `tests/features_surface.py`; the unmutated control passes 868 of 868 (`ev/mutants.txt`).

- the wood part's `volume_l` ignoring the configuration: one check red, "every vessel publishes the volume the model runs it at"
- the wood part's `volume_l` dropped: the same check red
- the setup topology's wood volume ignoring the configuration: one check red, wave 1's "every reader of a parsed number reads what EntryConfig reads"

## Notes

- Note: landing-order: this head contains wave 1 and does not carry its claims, so until #4853 is on main the drift check against main meets wave 1's fixture moves (`config_flow` and the coordinator captures) unclaimed. I derived this from the claim files and did not run it. The body says to land after #4853. Carry: #4853
- Note: stale-body: the live pull request body and head are still those of 839de51dda98. The new text is on `handoff-body/r12-fix-4867-w1` and names this head. Carry: dismissed: set when the head is pushed

## Evidence

- RESULT mutants=3 killed=3 survivors=0 control=868/868
- RESULT equivalence values=22 differences=0
- RESULT `env_drift.py --all 27de281a295b`: two fixtures moved, both claimed, 4 and 2 leaves, all `volume_l`; no unclaimed drift, no stale fixture, 57 scenarios (`ev/env_drift.txt`)
- RESULT `card_drift.mjs 27de281a295b`: 49 states moved and claimed, 1 identical
- RESULT the last reviewer's COP grid at this head: 31104 states, no contradiction
- RESULT `tests/card.mjs` and `tests/card_browser.mjs` in full: all passed. `tests/doc_claims.py` 478 of 478. `tests/structure.py` passed. `closure.py no-copies` and `env_drift.py --claims-only` pass (`ev/checks.txt`)
- RESULT `git merge-tree` against main 3bdc4461b2b3: exit 0
- `VERSION`, the manifest version, the release notes and the budgets are untouched by this change's own diff against wave 1.
- Carried from d256b6c3, since the Process view's code has not moved: the seven card mutants and the visual check. No screenshot was taken in this round.
- Built by this reviewer, not the finder: `ev/reviewer_equiv.py` and the three mutants above.
- Not run, left to CI: the gate, `tests/entities.py`, `tests/stress.py`, `tests/harness_headers.py`, `tests/typing_ruler.py`. The body reports `tests/stress.py` over its sweep CPU budget at this head and at wave 1's; I did not measure that. No check run existed at this head when read.
