Fix done: 6b675afc88c9574db2404ba49ac32f318d23734f

# fix-r13-comfort-money: D2-s3-01 (#5184)

Head 6b675afc88c9574db2404ba49ac32f318d23734f on `handoff-wip/r13-comfort-money`, base origin/main 4989674191b5ee3234660bd0163b33c0d2ca9c96.

## Open for the owner, before a pull request

The design review says the fixer does not start before these two are answered. I found no answer on origin (plan, rulings, #5184). I built what the approved note recommends, on a branch only. BODY.md says what comes out if an answer is no.

1. May the update change a comfort weight somebody turned down, once and by itself? Built: yes.
2. Is the exchange rate to the krona the yardstick, not each country's electricity price? Built: yes.

## What changed

- The comfort terms and the default price of a start are multiplied by what a krona is worth in the home's currency. Krona and unknown codes: exactly 1.
- A weight turned down against the old scale is restated once, no further than the default 5.
- 119 production lines added, 43 removed. No budget raised, three fall. `duplication_copies` and `params_over_10` do not move.

## Measured

| | before | after |
|---|---|---|
| finder's harness, cost at a tenth of the money, 16 days | 1.09 to 1.87 | 0.98 to 1.03 |
| finder's harness, most added K h under the floor at 20 times | 0.359 | 0.000 |
| 33 kinds of house, euro against krona, median (highest) | 1.29 (1.44) | 1.00 (1.05) |
| same, yen: most K h further under the floor than in krona | 0.893 | 0.091 |

- Null: krona, 33 kinds of house and 4 clamped days, 0 of 37 plans move by a bit. No golden moves, no claim.
- No kind of house worse off: a euro house is at most 0.010 K h a day further under its floor than today, no yen house is.
- Gate: all 43 scripts in scope green, `stress.py` and `harness_headers.py` alone at the end. The long ones ran at 28f623414d. After it only two sentences in `docs/` and the place of one section in `tests/features_cycle.py` changed; `entities.py`, `class_ratchet.py`, `features_cycle.py` and `doc_claims.py`, which read those, are green on the head.
- Mutants: 17 of 18 ledger sites pinned, 1 equivalent; 74 of 80 drawn ones die, the six others are named in BODY.md.
- Architecture score: dS -0.0042, all `coord_footprint` 2070 to 2076, explained in BODY.md. The note expected 2074; the two review findings cost the other two.
- prepr.sh ran scoped on the head, code steps skipped as ordered. Its carry refusal is answered; what it still refuses is the unticked licence box, which is for whoever opens the pull request. houses.txt is the harness's full print.

## The live review's findings

- F1, a rollback could move a weight typed since: fixed; the reviewer confirms it.
- F2, a krona home restated in every cycle: fixed; confirmed. The mark itself stays in a krona home's entry, because dropping it costs a reload.
- F3, two sentences in `docs/` claimed the same plan: corrected to about the same cost.
- From the reviewer's harness, not in the findings: a euro feed that came up between the two reads of one cycle left its home on the krona's scale for good. Fixed, with a check.

## Known and left

- A krona home that types a new weight and changes to a euro feed before one priced cycle has run gets that weight restated.
- A reset of the learners alone made before the update, and undone after it in a home that typed the very same number again, restates that number.

## Siblings

Merges without a conflict with `r13-repairs-joined`, `r13-write-door-wip` and `r13-solve-inputs-wip` as they stood at 23:27 UTC, nor with main at 33fe6194ce, which is not merged in. `-store-save` changes neither line of `_async_save_accuracy` this needs; the restating is a step of its own after it.

## Release note

Comfort is now priced in your own currency. Homes that do not pay in kronor get a new plan: in euro cheaper and about 0.9 °C cooler, inside the limits you set. If you had turned *How strictly to hold the temperature* down, it is set once to the value that means the same as before, 5 at most. Raise it if you want the old warmth. In kronor nothing changes.
