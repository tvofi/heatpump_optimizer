Fix review: merge 390da1ca9183a6c5db13dda9c4fc7b7735fc7f17
pending-ci: gate

Group R12-OWNER-CARD-MODULES, first round of the fix review. Reviewed: its own patch only, `c530e75d38cab4a3b7cd340d8b4005b6c9069296..390da1ca`, three files (the card, `tests/card.mjs`, `tests/ci_budgets.json`), against the design `5845efef` and its verdict. The whole card diff was read. The handoff's head was read again just before this was published and is the same.

## Does the card behave as before

Measured with a harness written for this review, not the fixer's: both cards in one process with the same frozen clock, comparing every markup string, class, value and drawn state, the service calls with their number of arguments, the stored settings and the armed timers.

| what | size | different |
|---|---|---|
| Installs: 1244, from the D12 enumerator, each layout x zones x wood x hot water x buffer x valve, each optional part, and 252 houses of 1, 2, 3, 4, 5, 6, 8, 12 and 32 zone groups | tile, Plan, Setup (every third in the layout editor), Savings, Advisor, Health, the process card | 0 |
| Sensors in each: live, unavailable, unknown, not assigned, gone, restored, without attributes; statistics under new and old ids; boost, block, away, quiet and weekly windows, manual plan; seven languages; light and dark; touch; storage off | drawn at random per install | 0 |
| Random gestures: pointer, key, wheel, typing, timers, refused service calls | 472 walks, 6608 steps, every service the card's buttons call reached | 0 |
| Storage whose very access throws | five pages and the legend | 0 |
| `tests/card_drift.mjs` against the base | 50 states | 0 |

One text differs outside any real installation: with no `callService` at all the engine's own words name another variable (`hass.callService` for `this.host.hass.callService`). It was normalised away.

Controls of the harness: eight wrong cards (open ends of a run, the answer flag of a call, the fields not read before a press, a page not opened at its top, the flow unit, two zones at most, an unheated row, the older id suffix) all come out different. Two of them read 0 on a first, short slice that held no zone groups and one because the page's scroll was not compared; both gaps were closed and all three then differed.

## Combination matrix, and no setup worse

Every row is byte-identical, more than two zone groups included, and it is the null control as well. No Python file, payload or service argument changes, so the plan has no input that moves; the independent plant would run the same program twice and was not run.

## The other points

| point | result |
|---|---|
| `tests/card.mjs` | passes at both ends: 2396 checks at the base, 2454 here, 58 more as the body says |
| `tests/card_browser.mjs` on the merged card | passes, 165 checks, the same at the base |
| Mutation proof | the new checks on the base's card: 42 fail, as the body says. Fifteen wrong cards of my own: each refused by at least one check (a copy without git fails one check by itself, which was taken off) |
| Counters | clone copies 47 -> 40, rule copies unmoved at 12, `score.py --diff` dS +0.2274; one row of `tests/ci_budgets.json` moves, down; no budget raised |
| Is the fall earned | yes: read site by site, each owner replaces statements that had to change together, and no copy was re-spelled to escape the counter |
| `tests/structure.py` | one red, `module_excess_loc` 19939 against 19930, the same at the base |
| `arch_score_head.py` | passes at both ends |
| Version, manifest, notes, claim files | untouched |
| Verdict's N1, N2, N3 | done, done, said in the body |
| Where the owner said to stop | respected: what is left has a reason in the design that holds where I checked it, and nothing was joined that differs in meaning |

Not run here, left to the gate: `tests/features.py`, `tests/entities.py`, the mutation table, and the figures the body quotes from them. The red history was not read here. No new or reshaped view, so no screenshots are owed.

## Findings

Note: carry-missing: Tidy in the layout editor is not carried to R12-NZONE-CYCLE-SURFACE. The fault is real and older than this group: the base and this head both take 3.3 s with 5 zone groups and give no answer in 40 s with 8. The round 12 roster has no word of it. No form stores groups yet, so nobody can meet it today; the roster row has to say that Tidy is bounded before one does.
Carry: R12-NZONE-CYCLE-SURFACE

Note: naming: `whyClock` was the clock of the "why is it idle" text and is now also the clock of the time axis, the tooltip and the expiry line. Its comment is right, its name is not.
Carry: dismissed: a rename changes no behaviour and is not worth a new head
