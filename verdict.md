Fix review: blocked 098bc64556fb3a1fefaa22ff46e531e90d71129a mutation-vacuous: dhw_learning.py:310 BOOLOP survives
pending-ci: gate

Reviewed: `659aa761a9` to 098bc64556fb3a1fefaa22ff46e531e90d71129a, own diff first. The spec is issue #4926, which the plan names as part 1 of R12-OWNER-LEARNED-EDITS. Production files are in `custom_components/heatpump_optimizer/`.

**The change itself is right.** What blocks is one missing check, and it is small.

## Blocking

1. **The condition that decides when the store is written has no test.** `dhw_learning.py` line 310 reads `if "cooling_rate" in stored and stored.get("cooling_configured") != self.configured`. I replaced `and` by `or`, the exact mutant `tests/mutation_table.py` makes (its BOOLOP, line 356). It passes all of `tests/features_model.py` (691 checks), `tests/features.py` (6,488), `tests/features_cycle.py` and `tests/features_surface.py`, none red. The body lists this site as "pinned by mutation-autofix". That job records mutants a test kills; it cannot pin one that survives, so `mutation` would stay red after the bot's commit. With the mutant, every start writes the store, also one where nothing changed and one on a new install.
   Fix wanted: in the #4926 section, a start with the setting unchanged leaves the stored document as it was, `updated_at` or the save count included, and a first start with an empty store writes nothing. The head already behaves so for the unchanged start (my probe 8), so no production line has to move. Then correct the row in the body.
   Carry: R12-OWNER-LEARNED-EDITS (item part1-save-check)

## Notes

2. Note: carry-missing: "Closes #4926" closes an issue with two of its points open. The issue asks that the page show the learned value in use, and that the same test cover every other setting a learner owns. The body says the first is not done, yet its forward-carry says "none". #4927 and #4928 cover the house heat loss and the solar settings, not the tank's page. Write "Part of #4926", or give the two points an owner before it closes. Solar settings are also missing from the body's list of what is not covered.
   Carry: R12-OWNER-LEARNED-EDITS (item tank-page-and-class-test)
3. Note: A weekly snapshot taken by an earlier release still brings the old rate back after an edit. It holds no record of the setting, so `superseded` cannot see the edit. Probe 4: edit to 0.9, restore such a snapshot, the model reads 0.3, and does so at the next start too. The ring holds eight weekly snapshots, and the automatic rollback after a drift alarm uses it, so this can happen for about two months after the update. It is no worse than today, so it does not block. The body's table says "new setting kept" for a snapshot from before an edit; that is true only of snapshots this release takes. Name the limit, or leave the cooling rate alone when a snapshot has no record.
   Carry: R12-OWNER-LEARNED-EDITS (item old-snapshot)
4. Note: A changed tank volume keeps the rate learned on the old tank, in °C per hour, which depends on the volume. It is as today and outside #4926, but it is the same class.
   Carry: R12-OWNER-LEARNED-EDITS (item tank-volume)
5. Note: `docs/configuration.md` 1525 calls the setting "a starting point only". The new sentence on the page ("Changing it restarts the learning from the new value") belongs there too.
   Carry: R12-OWNER-LEARNED-EDITS (item part1-docs)
6. Note: 4926 is the number of the issue. No pull request with this branch exists yet, so its number is still to be assigned.
   Carry: dismissed: paperwork at opening time

## What I ran

| Check | Base 659aa761a9 | Head |
|---|---|---|
| Edit to 0.9 after 300 samples, then a second start | 0.3, 0.3 | 0.9, 0.9 |
| Edit to each edge of the form, 0.05 and 3.0, two starts | 0.3 | 0.05 and 3.0, kept |
| Setting unset or unchanged | 0.3, 300 samples | 0.3, 300 samples |
| Start with nothing changed | store not written | store not written |
| Edit leaves the usage profile and the tank record alone | yes | yes |
| Unreadable record in the store | learned rate kept | learned rate kept, the next edit counts |
| `tests/features_model.py` | with the head's tests on the base's code, the three edit rows fail | 691 checks, all pass |

- **Mutants of mine**, the #4926 section alone, null passes. Killed: load ignores the edit (7 checks fail), the setting is not saved (5), an older store always gives way (2), `reset` forgets the setting (1). Survived: the store written at every start, which is finding 1, and an unreadable record taken as an edit, which the mutation tool does not make.
- **Other checks:** the body lint gives 0 errors and did not read the red history. The merge with main is clean. No version, notes, golden or claim file moves. The added sentence is in the same three places in all seven language files, and `strings.json` equals `en.json`.

## Combination matrix

Accepted. The comparison reads one number and never the kind of house, and it acts only where the tank's cooling is stored. Zones, emitters, valves, buffer, sources, actuators and cooling do not enter it. With the setting unchanged, the rate the model reads is the base's in every probe, so no plan can move there and there is no row whose cost could rise. After an edit the plan uses the value the user gave, which is what #4926 asks.

Not run: `tests/entities.py`, `tests/golden.py`, the typing check, the other scripts that reach this file, a real Home Assistant. A script I did not run could in principle kill the mutant; `tests/features.py` held the old pin on this file and does not. `tests/features.py` passes at the head as well.

I judge the block by the mutant, not by behaviour: no wrong value was found.

`run/` holds the probes, their output on both trees and the mutant scripts.
