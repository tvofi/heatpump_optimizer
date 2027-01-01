# Re-rating rounds 11, 12 and 13 blind by the new definition

Covers round 11 as well, as the orchestrator's note of 1 January asks. Run it only after the owner has approved the definition.

## Which findings

Product dimensions: D0, D1, D2, D4, D8, D9, D10, D12, D16, D17. "Surviving" = verified, weakened or unreproduced.

| Round | Where the judged list lies | medium and above | low | 15 % of low |
|---|---|---|---|---|
| 11 | `dev/audit/rounds/round11/JUDGE.json` on main | 50 (2 critical, 13 high, 35 medium) | 50 | 8 |
| 12 | `dev/audit/rounds/round12/plan/REGISTER-r12.json` on main | 156 (1, 35, 120) | 131 | 20 |
| 13 | `seats/judge-pass1/REPORT.json` on `handoff-wip/finder-r13-judge-pass1` | 68 (0, 2, 66) | 164 | 25 |
| together | | **274** | 345 | **53** |

That is 327 findings. A fifth of them (66) goes to both raters: **393 ratings**.

**Texts.** Round 11: `dev/audit/rounds/round11/D*/s*/REPORT.json`. Round 13: `FINDINGS.json` on `dispatch/judge-r13`. Round 12's list holds ids only. Of its 287 product findings, 163 (ids `D<n>-k...`) name an issue, and their finder reports lie at `r12pre/find/D<n>-k<m>`, as branches or under `refs/tags/archive/`. The other 124 (ids `D<n>-s...`) name no issue, and I did not find their reports on origin: the `audit-r12-find-*` archives I listed hold only D5, D6, D11, D13, D14 and D15. **First step: ask the orchestrator where these 124 texts are.** If they are lost, leave them out, say so, and compare round 12 on its `k` half only.

## How

1. A script, not a rater, builds the list: title, claim, mechanism, metric, the finder's number and the judge's number. It removes round, date, id, old severity, votes, issue numbers, commit hashes and the words critical, high, medium and low where they name a severity. It mixes the three rounds with a stated seed, gives new numbers and keeps the key in a file no rater sees.
2. Each finding is reduced to the same fields at the same length, since a round could otherwise be known by its style.
3. Two raters, each with the definition only. Each gives effect, reach, size and severity; a script computes the table's answer and returns any mismatch.
4. On the shared fifth, report same-level share and weighted kappa. Below 75 % the same, stop and repair the definition before using any count. A pair two levels apart, and every critical or high, goes to a third reader.
5. Use the stronger helper model for both. In this study the cheapest one agreed with me on 14 of 20 and the next one up on 18 of 20.
6. Low findings: if more than 2 of the 53 come out medium or above, rate all low ones of that round.

**Cost.** Measured here: 20 findings took 23,000 to 31,000 tokens of a helper, 40 took 34,000, 60 took 42,000. In batches of 40 the 393 ratings are 10 batches, about 340,000 helper tokens, each batch well under a minute. Building the list and reading the high ones comes on top and was not measured.

## Comparing the rounds fairly

The rounds did not search equally hard. Finder seats that left at least one product finding in the list: round 11, 29; round 12, 56 (two passes of 28); round 13, 61 (31 scopes, nearly all with two finders). Two finders on one scope also find the same fault twice, round 13's judge merged 47 such findings; I did not check how the lists of rounds 11 and 12 were cleaned.

- Give every count beside the number of finder seats, never alone. Findings per seat is a guide only: a second finder on the same scope finds fewer new faults than the first.
- Main comparison: only dimensions and scopes all three rounds covered, and one finder per scope. For round 13 take the first finder (numbers from 01), for round 12 one pass (`k`), for round 11 all. Then repeat with the second finders as a check.
- Merge the same fault across rounds before counting, and count a fault that is still open from an earlier round apart from a new one.
- For "faults the finders probably missed", use round 13's pairs: the share both finders found gives an estimate of what neither found. Rounds 11 and 12 cannot give it in the same way.
- A fall in medium and above counts as progress only if it also shows in this main comparison. Otherwise say that the effort differed.
