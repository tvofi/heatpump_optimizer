Fix review: merge 234636260883dc03469743ed51e9451873fd8252
pending-ci: gate

R12-MOVE-M5-CARD-SPLIT, part 1 of 4, round 3, read as the delta 60783008d5db..234636260883 (one commit: two lines of the card, and `tests/card.mjs`). Base 3d8f8bb614fb8ea0a2c2f3b96d02f59e549e8411. Design d7b6d60b4246. Body read at 339e3561; it was updated for this head and names it.

## The finding of 487c383f

- `processOn` turned a state into a number by itself: **resolved**. It calls `processNumber` now. Old against new over 41 entities (missing, empty, texts, words, upper case, infinities, exponents, hex, numbers, booleans, a list, an object): 0 differ, and all three answers (true, false, null) occur.
- The check could not follow a state through a local: **resolved**. The card of 60783008 is refused and `processOn` is named. `processOn` with its own `parseFloat(s)`, and with `raw = st.state, v = Number(raw)`, is refused. So is `solarFallback` with its own `Number`.
- The body's null history row, its head, its check count and its list of inputs that read differently: **resolved** in the body at 339e3561.

## The class, enumerated by this reviewer

A syntax-tree trace of the whole card, not the fixer's text search: every read of `.state`, by dot, by bracket or unpacked, followed through locals, later assignments, `String`, trims and defaults, into any `Number`, `parseFloat`, `parseInt`, finite test, `readNumber`, `num`, `Math` call, unary sign, arithmetic or ordering.
At this head it finds `stateNumber`, `absorb`, `advisorRow`, `processNumber`, and nothing else that makes a number. `planAge` (two places) and `healthPlanHtml` read a state as a date. One `typeof` in `processReader` answers a text. At 60783008 the same trace also finds `processOn`, so it can see the fault.
Following calls and return values as well adds no reader of an entity's state: what it adds are functions named `num` that share a name with the one in `absorb`, and `readNumber` itself.
Each of the four has its reason in the body and in the check. The class is closed.

## Combinations of installs (orders 1 and 2 of the inbox)

This part is a refactor of the card and changes no plan and no actuator write, so hours under the minimum, overshoot, cost, starts and hot water cannot move and were not simulated. What can move is what the card draws, and that was compared per install.
The design's `proto/render_matrix.mjs`, base against this head: 2095 cells over buffer tank, extra heat, mixing valve, hot water and diverter, zones, each optional sensor live, unavailable, unknown and empty, plan sensors, windows, wood fuel and three languages. 769 distinct outputs, 0 different, none threw. Its own perturbation moves 191 cells, so it can see a change. The tool says it did not reach the process view without a switch (4 cells) and one picker cell for each of ten optional entities.

## Notes

- Note: check-reach: the new check does not see four spellings: a local assigned after its declaration, `st["state"]`, `Math.round(st.state)` and `st.state * 1`. Planted in `processOn`, each passes. The card holds none of them today, by the trace above. The comment "every function that turns an entity's state into a number" says a little more than the search does.
  Carry: dismissed: no such reader in the card today
- Note: boundary-unpinned: `processOn` with `v >= 0` for `v > 0` passes all 2320 checks of `tests/card.mjs`: no check pins that a switch reading "0" is off. The comparison is unchanged by this part, and the gap is older than it. Dropping the null case instead fails 20 checks.
  Carry: dismissed: a gap older than this part and behaviour unchanged

## Measured at this head

- `tests/card.mjs`: 2320 ok, 0 fail. At 60783008: 2319. At the base: 2307.
- `tests/card_browser.mjs`: 165 ok, 0 fail.
- `tests/card_drift.mjs` against 3d8f8bb6 and against 60783008: identical in all 50 states. No picture changes, so no contact sheet was taken.
- `score.py --diff 3d8f8bb6`: dS +0.1844, card_clone_copies 99 -> 87, card_rule_copies 67 -> 39. `tests/ci_budgets.json` records 87 and 39, both lower.
- `tests/entities.py`: read to 3361 ok lines, not to its end, which is left to the gate. The three real reds so far are the three the brief names as the base's (the unpinned total, the stale _relaxed_plans mark, and the committed table's own count, which the body traces to coordinator_private_reach).
- Base to head changes three files: the card, `tests/card.mjs`, `tests/ci_budgets.json`. No claim file, golden, `VERSION`, manifest or release note.

## Harnesses

The syntax-tree trace, the planted copies and the old-against-new run of `processOn` are this reviewer's own and are not committed. The render matrix is the design's.

## Not run here

- The gate, the mutation table, and the closing `carry_audit.py check` (no review packet came with this dispatch).
- The red history of the commits below this one.
- The merge with `origin/main`: the body names its one conflict, `CARD_VERSION`, as the base's.
