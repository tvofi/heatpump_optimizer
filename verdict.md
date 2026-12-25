Fix review: merge f4eb135aaa7fc5b9ad8fd68ad3d7ff7a51e33da5
pending-ci: gate

R12-LEDGERED-SURVIVORS part 1 (#4700), first review round. Reviewed: the difference from 2a8916addd914e0c37f925dba6213fc30d3e0ad0 (one commit, under `tests/` only). The head contains `origin/main` 638ef80fdb1f990188cb8d0341f410251e81b5bf, so the head is the merged tree.

## What was measured

The mutant driver is the reviewer's own. It takes the 51 sites from the base's inventory, mutates one line at a time in detached worktrees, and runs either the new check block with only the top-level code it needs, or the whole suite.

- Finder's harness (M5_pin, sha1 1477288e5229db2adb9b3bbb0f19b239ea84f75b, list-unpinned, the four modules): 51 unpinned sites at the base (26, 21, 4, 0), 0 at the head.
- 51 of 51 mutants are killed. 44 turn a new #4700 check red in the block alone. The other 7 (`room_source.py` lines 280, 282, 530, 532, 556, 742, 744) were driven through the whole inputs suite and are killed by checks that were there before, as the body says. Two of these, 280 and 282, end the suite with an exception, which the tool's kill rule counts as one failure.
- All 24 new checks fail on at least one of the 51 mutants, and all 24 pass on the head.
- Whole suites on the head: inputs 298 of 298, surface 1335 of 1335, entities 3357 of 3357, structure ratchet passed.
- Null control: a comment-only edit in `room_source.py` leaves the new block green. The body's null controls in the other two modules were not repeated.
- The 44 ledger rows are exactly the 44 anchors of the 51 sites. The 27 entries removed from `tests/mutation_survivors.json` are all among them; nothing was added there.
- 18 further mutants of the reviewer's own: 14 turn a new check red, 2 more are killed by the suites' older checks, 2 survive (note 2 has one; the other drops the month-end limit in `cutoff_utc`, which the only production caller, `_backfill_cutoffs`, already applies to every closed month).
- No test re-implements a production formula: expected values are literals worked out from the fixture. No production line, budget, golden file, claim file, VERSION or release note changes. No equivalence is recorded, so there is no proof to check.

## The mutation table

- `tests/mutation_table.py --scope changed --base 2a8916ad` on the head: rc 0; 420 unpinned sites, 471 at the base; no production file in scope.
- The same with `--base origin/main`: the ledger agrees with the inventory, 420 against 474 on main. Its sampled drive did NOT finish: the reviewer stopped it after about 50 minutes with no mutant verdict and no rc. The production lines in that scope are batch D1's, none is this change's. The drive is left to CI.

## Findings

1. Note: redundant-check: some surface sites were already killed at the base, where the body names only seven guards in the inputs suite. Two were sampled on the whole surface suite at the base, `scenario_offer.py:725` GUARD_OFF and `scenario_savings.py:597` BOOLOP; both are red there. The other surface sites were not driven at the base. The pins are true either way.
   Carry: dismissed: harmless overlap between checks
2. Note: loose-bound: `COEFF_MIN_EXCESS_SPREAD_K` at 2.9 instead of 3.0 passes the whole inputs suite; the checks try a spread of 2 K, exactly 3 K and 5 K, so a value between 2 and 3 K is not told apart. The tool's own mutant (6.0) and both comparison mutants are killed.
   Carry: dismissed: outside the ledger's operators
3. Note: unreachable-domain: the kill of `a_pre >= 0` calls `_apply_backfilled_totals` with 0 covered hours, which its only caller excludes. The body says so.
   Carry: dismissed: disclosed in the body

RESULT mutants=51 killed=51
RESULT new_checks=24 seen_failing=24
RESULT ledger_unpinned_sites base=51 head=0
