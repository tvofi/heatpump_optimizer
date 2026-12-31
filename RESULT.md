Fix done: 921c65d7c6a3ad1d67690ea201609b2c3bf56128

# fix-r13-finder-scope-5

Head 921c65d7c6a3ad1d67690ea201609b2c3bf56128 on `handoff-wip/r13-finder-scope-5`: one commit on 573e64a00804b0a5f207af6beaeb242bfeccdb5f, then a merge of main d04c3bef186f3f4df0bc8d4eead12773a32b869c. No pull request, no finder run.

## What changed

- `--accept-open` and `no-bundle` are removed from `closeout.py` (argument, constant, condition, help, self-test rows) and from its instrument page. `git grep` outside `dev/audit/rounds` finds no other text naming them. The driver still writes that no bundle was handed over (`NO_BUNDLE` in `audit-find.js`); it is one unfinished reason among the others.
- A refusal for a step now lists the short count and every unfinished reason, so nothing hides behind the first one.
- Self-test rows: only the missing bundle; a crashed rehearsal beside it; a relaunch that examined 1 of 3; an overdue carried item. All open, each naming what is missing.

```
 tools/audit/seat/closeout.py                | 54 ++++++++++-------------------
 tools/audit/seat/instruments/closeout.py.md |  2 +-
 2 files changed, 20 insertions(+), 36 deletions(-)
```
(against the base 573e64a008)

## Checks

| check | result |
|---|---|
| the review's `close2.py` | every row open; the whole-ledger null is `[]` |
| the review's `e2e.mjs` with `close_e2e.py` | every row open, with and without the old flag (the harness still sets the attribute, which is now ignored) |
| mutation: unfinished reasons dropped | 4 self-test checks red |
| `closeout.py --self-test` | 92 checks, 0 failed |
| `enumerate.py --self-test` | 184 arms passed |
| `check-wave-script.mjs` | 383 passed, 0 failed |
| `policy_lint.mjs --budgets`, `tests/structure.py` | passed |
| `prepr.sh` with the body, scoped | rc 0; code steps and closures skipped; red history not read here |

`prepr.sh` ran three times: the first two refused the body (missing `## Approval`, then carry lines it would not take), and only the body changed between runs.

## The review's notes

None is a one-line change, so none was built. The group the review named, R12-OWNER-FINDER-PAIRS, is done on the round-12 roster, and the carry check refuses it.

- Note A, one finding can become several. Carry: dismissed: no finding is lost and the judge removes duplicates
- Note B, an id can move. Carry: dismissed: needs a report that breaks its own numbering
- Note C, what could go. Carry: dismissed: removing them loses a check on an understated universe

One consequence, as the review said: from round 13 a round with no bundle stays open on D15, and an overdue carried D15 item keeps it open too.
