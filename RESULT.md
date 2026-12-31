Fix review: merge 921c65d7c6a3ad1d67690ea201609b2c3bf56128

# review-r13-finder-scope-6

Head 921c65d7c6a3ad1d67690ea201609b2c3bf56128 on `handoff-wip/r13-finder-scope-5`; the delta from 573e64a00804b0a5f207af6beaeb242bfeccdb5f without main's own files: `closeout.py` and its instrument page. Sixth review round (a re-cut has been owed since the fourth). The blocker of the last review is gone. One comment still describes the removed exception (note A): repair it before the pull request opens. No finder was run: fake seats drive the committed driver.

| question | answer |
|---|---|
| 1. the exception | gone from the code, and nothing else accepts an open D15 step; one comment in `audit-find.js` still says a call can accept it (note A) |
| 2. a round can close | yes, two ways, on ledgers the driver itself wrote |
| 3. the join with main | clean; both sides' clauses are there |
| 4. the body | what it says is right except one overstatement; it leaves out what the lead must do and which paths are code-owned (notes B, C) |

## 1. The exception

The last review's five open rows and its control, with its own harness (`close2.py`; `e2e.mjs` then `close_e2e.py`), D15.M1:

| recorded for the step | 573e64a008, with the flag (last review) | head |
|---|---|---|
| control: only the missing bundle | closes | open: 0 of 1, and the bundle named |
| and a crashed rehearsal | **closes** | open, names both |
| relaunched with three bundles, 1 of 3 examined, its twin not relaunched | **closes** | open: 1 of 3, 2 not reached |
| and an overdue carried item | **closes** | open, names it |
| short, without the no-bundle line | open | open |
| D3.M3 short, or carrying the same sentence | open | open |

- The first row changed on purpose: a missing bundle now keeps the round open as well.
- The harness still sets the old attribute; the answers with and without it are identical. Three more planted rows (twin only, 5 of 9, no row) are open too.
- The first column is the last review's reading, not re-run here.

## 2. A round can close

`whole.mjs` (mine) takes the ledger the driver hands intake, all 18 dimensions, and `close_whole.py` asks `round_open`:

| round | open |
|---|---|
| bundles handed, everything examined | none |
| no bundle first, then all six D15 seats relaunched with the bundles | none: the old no-bundle lines go |
| control: either ledger with one D15 step cut to 1 of 3 | D15.M1, alone |

`close2.py`'s planted whole ledger also closes.

## Mutation proof (`mut.py`, mine; the self-test in a copy)

| revert | red checks |
|---|---|
| none (null) | 0 |
| unfinished reasons dropped (the body's) | 4, the four the body names |
| the counts dropped | 6 |
| only the first reason shown | 3 |
| the D15 exception put back | 4 |
| `run()` does not ask | 1 |
| the owner-only dimension not skipped | 12 |

## 3. The join with main d04c3bef186f3f4df0bc8d4eead12773a32b869c

- `git merge-tree` of the branch commit 9eb53d0f8d and main gives the head's own tree, d5e42aec81, so nothing was resolved by hand.
- Main moved to 718a1296a75310becb712074a1a93a5ffbb8ff2e during this review (#5036): two roster files, neither in this diff. The head merges with it cleanly (`git merge-tree` rc 0). The tests were run on the head, not on that join.
- Both sides touched two files. `COMMON.md` holds main's "Examine again what an earlier round covered" and "never excused from them", and the branch's "re-run once, then open" and "relaunched on it in this round"; they agree. `closeout.py` holds main's living-document refusal and the branch's `round_open`, each asked in `run()` before anything is written.

## 4. Checks

`closeout.py` 92 checks, `enumerate.py` 184 arms, `check-wave-script.mjs` 383: 0 failed, as the body says. `round_metrics.py --self-test`, `policy_lint.mjs --budgets` and `tests/structure.py` pass. No budget, `VERSION`, notes, `tests/` or `custom_components/` file is in the diff. Main has no `round_open`, as the null control says. The ruling is in `RULINGS.md`, dated 2026-12-31. The body lint gives 0 errors; the red history was not read here. `prepr.sh` was not run again.

## Notes, none of them blocking

**Note: stale-comment: A. The exception is still described in `audit-find.js`, lines 275 and 276.** "closeout.py closes over it only where the closing call accepts it by name" is false at this head. The builder searched for the flag's name, which this sentence does not contain. It is a comment and no behaviour follows it, so it does not block; but it is the one place where question 1 is not met. Replace the three comment lines with:

```
// D15 with no bundle: the reason its steps stay open, carried in the report
// itself so it reaches intake from a box file. Nothing accepts it: the round
// stays open until a bundle is examined.
```

The new head then needs a read of that comment only.
Carry: dismissed: repaired on this branch before the pull request opens

**Note: body: B. One overstatement.** `run()` prints the first ten open steps and cuts each reason at 80 characters; the total is always printed. Replace the last sentence of the fourth bullet with: "Nothing accepts an open step. A refusal gives the number of open steps and, for the first ten, the short count and each unfinished reason, cut at 80 characters."
Carry: dismissed: replacement text given here

**Note: body: C. What the lead must do, and what the owner is asked to approve.** The body tells a finder what changes. It does not say what changes for the lead or a verifier, and names no path. Add after the bullets:

"- The lead relaunches what a run leaves: its `open` goes back as `args.left`, with `box`, and `from: "intake"` follows. A D15 seat left without a bundle is relaunched with `debug_bundle`. Until those steps close, the round cannot.
- A verifier does nothing differently. The verify run now also returns `corroborations`, the findings that confirm an open issue, apart from the findings it verifies.
- `scopes.json` widens the universes of D4, D8, D10 and D12. D14's stop rule counts a new instance of any class, not only of an open one."

And in `## Approval`: "Code-owned here: `audit-find.js`, `audit-verify.js`, decision 0018, the briefs D0, D1, D5, D9, D14 and D15, `COMMON.md` and `round_metrics.py`. The other six files have no code owner."
Carry: dismissed: replacement text given here

**Note: consequence: D.** From round 13 a round with no bundle cannot be closed by `closeout.py` at all, and an overdue carried D15 item holds it open too. That is what the ruling's text and `D15.md` now say, and the body says the first half.
Carry: dismissed: intended by the ruling
