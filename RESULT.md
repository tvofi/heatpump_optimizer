Fix review: merge d5d752131fcc6bd834cc601ec1610dc3cc679909

Group R13-SOLVE-INPUTS (#5221, D1-s3-82) against its merge base 4989674191, called main. Main at 054dccdb97 has only governance changes since; the head merges with it cleanly. No bus nonce came with this brief.

## Blocking findings
None.

A repair only: no plan, command or stored figure of a home changes. What the card, the tiles and the fuse advice answer changes in houses with a limit of their own.

## Notes
- Note: docs-wording: `docs/dashboard-card.md:561`, "An answer with nothing changed therefore costs the same as the plan", holds for the money the card shows: the month was 0 in all 36 of my asks. The service's `cost_delta` is not always 0: up to -0.16 right after the plan, -0.35 to 0.72 once the quarter has turned. Carry: R13-WHAT-IF-PAGE
- Note: test-gap: `SolveReadings.passing` without `room_heat_kw` passes `features_cycle.py` and `features_plan.py`. In a house whose only passing heat is a stove, the far end of a schedule's range would then be priced with today's stove and no check would say so. The code is right. It is my own mutant, no site of the table. Carry: R13-WHAT-IF-PAGE
- Note: carry-missing: the body's carry (an ask during an absence with no return in the plan lifts the setback) is not in the roster's entry yet, as the body says; whoever may push the roster writes it at the merge. Carry: R13-WHAT-IF-PAGE
- Note: main too: the fuse advice compares the cold of an ask without today's fire with that of a plan that has it. At -22 C the shortfall reads 1.13 C with no fire, 2.79 with one of 2 kW, the same at both ends. It errs to "not feasible". Carry: dismissed: errs on the safe side and is the same on main

## What I ran
- The group's harness, main / head: `ask` 84 of 85 houses differ, 184 fields / 0; `answer` 7 of 12 move / 0, perturbed 1; `stale` 1 / 0, perturbed 1; `plan` 85 lines equal; `month` 0 / 0, lines equal. All as the body says. The finder's own script is on no ref, as the builder says; this is the builder's rebuild of it.
- `probe_jobs.py` (mine): four zone groups with the room lift, slab without hot water, two zones with a shunt, combi store with a second tank, fuse with capacity and mold guard, on/off pump with quiet windows, weekend and holiday figures; each at home, in economy, with an open window, with a manual plan, cooling and away 6 h. 350 asks that restate a configured figure: 0 differ from the plan's job, 258 on main. Every reading moved and the clock put on 31 minutes between plan and background ask: 0 of 14 differ, 14 on main.
- `probe_day.py` (mine), commands, plans and stores to the byte, a manual plan and a restart in each: groups, combi with buffer, fuse with capacity and mold, cooling, slab without hot water, 24 h: equal, and equal again with card asks between the cycles. Cost, coldest room and starts therefore the same.
- Two zones with a shunt and quiet windows: 6 cycles only, equal. Its solves are long: both 24 h runs hit my 15 minute limit. A 10 h run differed between the trees from the second cycle, because the pace of a solve is set from measured seconds on a loaded box; with that time held still the two are equal. No asks were walked in this house.
- Cap of 3 kW, a month: 52.54 with and without a hot-water manual plan, at both ends. `probe_fuse.py`: the verdicts equal main's. The month of 16 A for 20 A goes from -297.06 to -117.80, since the live side now has its own 20 A.
- 18 mutants of mine, one or more per changed rule: 12 killed by `features_cycle.py`, 5 more by `features_plan.py`, 1 lives (above). The overtaken ask's guard and the month without pins, both named in the body, are among the killed.
- At the head: `features_cycle.py` 119 green, `structure.py` passes with no raise, archscore dS +0.0028. `VERSION`, manifest, release notes and both claim files unchanged, and no golden moved in the diff.
- Not run: the whole gate (the builder ran it at fb6a3e322a and the repaired scripts after it, not the whole at the head), the mutation table, `env_drift.py --all` (I started and stopped it). Red history not read here (boxlint).

## By reading
- One moment: the card's hubs, arrays, pins and readings are taken without an await between them, once its slot is held. A background ask reads only its record. A refused ask spends nothing, a failed one holds its failure. After a restart there is no plan, so an ask is refused.
- No tile asks for a lowest room, so none is lowered twice by economy. Asked firewood is billed once in the cost; its fuel price enters the savings alone.
- The two earlier reviews' findings are settled; production has changed since the second in two field defaults only (390f304b2c to the head).

Docs: what a what-if is held to, a failed ask's answer, the fuse advice's basis | what-if, simulate, fuse advisor, price tile | none made false; the wording note above

## Decided in the owner's place
The sentence in `docs/dashboard-card.md` is a note and no block: the card shows only the monthly money, and that is 0.
