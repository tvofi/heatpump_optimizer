Fix done: 9e4fa3f13fad23d14dd8c097cd3dd1652a8795bb
Group R13-SEAM-HOLD-LEDGER, on refs/heads/handoff-wip/r13-hold-ledger-d: a7838d0513, the write door's 3e772162f00f, main at f67d358409. Title and body: TITLE.txt, BODY.md. Ready for its delta review.

## Not met, or to know first
- `tests / mutation` stays red against main on 17 lines of the write door that have no pin yet; none is this group's. They stand in the body under "Unpinned sites". Carry: R13-SEAM-WRITE-DOOR
- The scoped gate's scripts ran one by one, not through run.sh, and 34 of them on the head before main was merged in. Again on the last product tree: features_actuation, features_cycle, features_surface, class_ratchet, finite_boundary, guard_pins, typing_ruler, env_drift --all, card_drift, stress. entities.py (3528), doc_claims.py and harness_headers.py whole at the last head.
- Main was merged because it conflicted (docs/architecture.md, tests/closures.json, both lists) and check scopes refused D6 s8 at 4507 of 4500 units; joined it holds 4240. No scope was edited.

## The findings, before (a7838d0513) and after
1. Rename after an update from v12.0.0: 888 entities left in 720 exits, now 0; with two plan steps between, 0; v12.0.0 itself 0. Every stored hold gets its registry id at the first load. Where the registry keeps neither name and the last value is unknown, the new name counts as the same entity, as in v12.0.0. A replaced device in that one case gets the old one's value: limit 5 of the body. Carry: dismissed: as v12.0.0
2. Back to v12.0.0 in a hold: 228 left in 120 exits right after going back, 80 after more plan steps; with Off first 0 in 360. The sentence is in docs/configuration.md and the body's release-note line. tests/doc_claims.py has one reasoned exemption for it, as user pages may name no version. Carry: dismissed: a sentence, as the review asked
3. Off behind a call that never returns: frequency 45, valve 18, hot-water pump off after two ticks; now 70, 22 and on at once (write door alone: after one tick). Only the key whose call hangs waits. Carry: dismissed: repaired here
4. Seven rules without a check (the four, and remove-forgets-left, slot-restored-any-entity, follow-keeps-old-registry-id): each has one now. 40 mutants: 39 die in the new section, silent-ours-without-windows in the whole script (the review's run). Carry: dismissed: repaired here

## The join
- Conflicts resolved as the review gives them. Findings 1 to 3 were measured again on the joined tree, and 1 once more after main.
- features_cycle.py asks for frequency and valve as well; features_surface.py seeds `dropped`, as `night_before` is gone.
- Two reads of the write door had no disposition in entities.py and one typing error showed on the joined tree: both repaired here. Carry: R13-SEAM-WRITE-DOOR

## Null control
- 1296 houses against the write door joined with main: 0 moved; with one restore lost, 1296. The review's 60 other houses: 0 moved in 3420 calls and in the stores to the byte; 36 get the same calls in another order on a stale plan, as before.
- An update from v12.0.0 alone, 4590 runs: 0 left of 2694. All 57 goldens unmoved against main.
- The finders' harnesses h1, h2, h4, h6, h7, h8, h10, f71, f74, f75, f76 on the joined tree: the body's figures hold.

## Pins, budgets
- Seven sites pinned, none survives; `mutation_table.py --scope changed --max 0` against the write door: empty pool. No budget raised; max_class_loc and module_excess_loc fall. archscore dS +0.0056.
- prepr.sh, scoped, code and closure steps skipped as ordered: rc=0 at this head with this body.
