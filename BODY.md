This changes what finders must do. Each round, every finder covers the whole universe of its dimension, ground an earlier round covered included, under tvofi's ruling in `dev/programme/RULINGS.md` dated 2026-12-31.

- A report whose counts do not close is run once more and kept; the two are merged, and what still does not close stays open. A relaunch is merged with what the box branch holds, read before any seat runs and read back after the push.
- A universe of 0 stands only where `enumerate.py --seat-counts` printed 0 for that seat.
- D15 owes every bundle the register lists. With none handed to the round it stays open.
- From round 13, `closeout.py --apply` refuses while a step the ledger lists, of a dimension that is not owner-only, has no closed row. Nothing accepts an open step, and each refusal names the short count and every unfinished reason.
- The seat briefs, `COMMON.md`, decision 0018's trim amendment (round 12 only) and the wave-script checks follow.

## Head

921c65d7c6a3ad1d67690ea201609b2c3bf56128 (the branch joined with main d04c3bef186f3f4df0bc8d4eead12773a32b869c)

## Mutation proof

Dropping the unfinished reasons from `round_open` turns four checks of `closeout.py --self-test` red: "an unfinished step keeps it open", "D15 with no bundle is open, naming it and the count", "a crashed rehearsal is named beside it" and "an overdue carried item is named beside it".

## Null control

Main has no `round_open`, so its closeout asks nothing of the ledger. At the head, a whole ledger passes, the owner-only dimension unnamed, and a round-12 roster is not held to the check.

## Figures

- 92 checks, 0 failed: `python3 tools/audit/seat/closeout.py --self-test`
- 184 arms passed: `python3 tools/audit/enumerate.py --self-test`
- 383 passed, 0 failed: `node tools/policy/check-wave-script.mjs`

## Red checks

none

## Forward-carry

none

## Approval

This changes policy, so it merges only on the owner's approving review at its head. The rule it builds is tvofi's ruling of 2026-12-31 in `dev/programme/RULINGS.md`.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
