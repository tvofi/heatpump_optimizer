Fix review: merge d95f382e9e3de2686eb40631d891ee41332190d3
pending-ci: gate

Group R12-SEAM-money-tariff-F, one commit on 18316ac139aae34ba22847e37cf577de8c60dd02, round 1. The body names this head.

## The three findings

| Finding | At this head | Number |
|---|---|---|
| D17-s1-01 | closed | of 4 edited fields, those overwritten when the page is saved with the same product: 4 at the base, 0 at the head, for each of the 2 products |
| D1-s3-06 | open; neither the head nor the body closes it | 0 lines of `price_model.py` or of any Tibber payload or token reader change, so whatever it reads at the base it reads here |
| D1-s3-74 | open; neither the head nor the body closes it | the same 0 lines |

The body lists the last two as unbuilt. Their claims have no text: 0 sections in the finding texts at f6b271e8 and 270ae5a7, and the round-12 register on plan/r12 holds only id, severity and class (P1). I could not measure either one.

## What I ran

- The finder's harness (`dso_product_reapply.py`, r12pre/find/D17-k1) at both ends: edits_lost 6/6 at the base, 0/6 at the head; null control 0/6 and first selection 2/2 at both.
- My own harness, built for this review: the real `_SAVES["grid_fees"]` row over 7 stored values (key absent, null, none, empty, a retired id, each product) and 5 submits (none, the retired id, each product, key left out). The head differs from the base only where the product equals the stored one. A new product still writes 4 of 4, and the stored config is not mutated.
- The two callers of that row, the options page and the assistant's review, were read: both pass the config from before the save, so the comparison is against the product in force.
- Mutation proof: guard off at line 2073 fails 1 of 1178 checks in `config_flow_steps.py`, the one named for the finding; guard off at line 3847 fails 6. Unmutated: 1178 passed.
- The new P2 row `dso_product_write`: a second caller of `apply_catalog` planted in `config_flow.py` turns the P2 owners check in `entities.py` red and is named there.
- `structure.py` passes, no budget is raised, archscore dS +0.0000. `VERSION`, the manifest, the release notes and the goldens and claim files are untouched.
- `entities.py` in full at both ends: 8 of 3337 fail at the head and 8 of 3336 at the base, under the same check names. The unpinned total reads 1138 at the head and 1136 at the base (cap 779); the two added sites are the guards at lines 2073 and 3847, both killed above and awaiting their pin.

## The same function on handoff/r12-fix-config-flow-input at ea9f52cb

The claim holds. `_apply_dso_catalog` is byte-identical on both heads (sha256 c330647a...), and so is the `dso_product` text in all seven files. The three-way merge of the two heads is clean in `config_flow.py`, the strings, the translations and the tests, holds one copy of the function, and passes all 1290 checks of `config_flow_steps.py`. The two heads do conflict in `docs/configuration.md`; the same conflict appears between that branch and 18316ac1 alone, so this commit does not cause it.

## Settlement and solve

The diff reaches neither the settlement nor a solve, so ADR-R12-052 does not bind it and there are no evaluations to count.

## Class

The body's rule (the `finish` functions and rows of `_SAVES`) names every page save that writes keys the user did not submit. I read `_SAVES` against it for the catalogue: `apply_catalog` has one production caller, fixed here.

## Notes, none blocks

1. Note: carry-missing: the body's Forward-carry says `none` although D1-s3-06 and D1-s3-74 stay open in this group. Their claim texts have to be recovered before anyone can build them. Carry: R12-SEAM-money-tariff-F
2. Note: test-gap: replacing the currency in `_grid_fee_errors` with an empty string passes all 1178 checks of `config_flow_steps.py`. The line only moved in this diff, and I did not run the mutant against other scripts. Carry: dismissed: behaviour unchanged here
3. Note: body-figure: under Red checks the body speaks of 617 unpinned sites and lists two; the wider figure was not re-derived. Carry: dismissed: paperwork of the stack
