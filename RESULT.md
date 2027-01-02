Second review: no blocking finding d5b45ea6c6487a70e1c514bd6711b0dd24433801
Group R13-SOLVE-INPUTS (#5221, D1-s3-82), the whole production change against its merge base 4989674191, called main below. I read seven heads as they came. My probes ran at 390f304b2c; the one line changed since is a test's (its list of the solve process's callers, which equals the code again). Four blocking findings went to the fixer and each is settled, measured again by my own probes with main beside it on the same machine.

## Blocking findings: sent, settled
1. At 0c8e99a874, sent 23:04Z: a list or a dict stored in one of the four silent-mode slots ended every cycle without a plan (`quiet_windows.state_snapshot` made a set of the raw slot values); main plans that house. Settled at 075700fc9b.
2. At 0c8e99a874, sent 23:15Z: two readers judged one sensor. The tiles and the fuse advice lost the pump's silent ceiling, with a false warning each cycle, and the live plan's own ceiling rose from 3.0 to 4.7 kW from its second hour when a polled sensor repeated its value. Settled at 075700fc9b: one value, judged by the live reader.
3. At 075700fc9b, sent 23:39Z: a month's figure moved with what the house drew that minute, and the far end of a comfort question's range with today's manual plan and fire as well. With 9 kW on in the house the lowest room one degree lower went from -100.32 to -293.49 and the cap tile from 74.25 to 0.0. Settled at 26199074ca.
4. At 075700fc9b, sent 23:45Z: the weekly advice said yes to a smaller main fuse because a stove was warm that day (`feasible True, 0.0`; main `False, 0.56`), and that answer stands seven days. Settled at 390f304b2c.

## Low, none blocking
- Main too: a card's question steps the duty switch's record (`_solve_hubs`, then `duty_switch._fields` writes `solve_before`, which the arbiter reads back until the next solve). With shortest legs of 20 minutes, 446 of 4000 random plans are then served in other legs in their first half hour.
- Main too, and there far larger with a manual plan, a fire or a full fuse: `cost_delta` of a question that changes nothing is up to -0.12 after a warm start and up to -1.15 on a slow computer that holds its first steps. `docs/dashboard-card.md:561` ("An answer with nothing changed therefore costs the same as the plan") promises more than that. The money the card shows, the steady month, is 0 in every case.
- An open window ends within the day too, and `SolveReadings.lasting` keeps its lowered floor: the card's answer to a 75 % cap goes from 49.86 on main to 44.45 while a window is open (main's tile reads 44.45 already).
- Main too: the cap the fuse advice asks for is the smaller fuse less what the house draws this minute, for an answer of seven days (`fuse_advisor.py:81`).
- With something passing, a comfort question costs one solve more (`bought` in `_price_ask`), and a failure of that solve loses the whole answer, where a failed steady pair loses only the month. Read, not met.

## Every input of a solve: main's live plan / its card question / its background question -> here
- Clock: the pipeline's / own, read again for the hubs and the pins / the moment it asks -> card: one `now` and one quarter for hubs, arrays and pins; background: the record's start.
- Prices, weather, sun, humidity, PV: `_forecast_arrays` / its own call / read again -> background: the record's arrays.
- Tariff, peaks, base load, export price, comfort weight, holidays, learned corrections, hot-water draws, band, tanks, house state: `_solve_hubs` / the same / the record -> unchanged.
- Away, economy, open window: always / only while away / the record -> always; an asked lowest room is lowered as the configured one.
- Manual plan: live only -> every question; left out of a month's figure and of the fuse advice.
- Main fuse, learned capacity: live only -> every question; the month and the fuse advice take the fuse without what the house draws now.
- Silent ceiling, silent and off windows: live reader / snapshot reader / the same -> one value for all.
- Fire, room stove, wood price: live only, a question had only the wood it asked for -> every question, asked wood on top; left out of the month.
- Second source, room lift, margins, mold floor, blocked channels, mode, charge and run flags, learned first steps: read in each place -> one frozen reading; the second source's `observe` stays with the live plan.
- Only in the live plan, as on main: held first steps, a shortened budget, the warm start.

## Followed to the end and found right
- One solve, one moment: `_solve_record`, `_solve_readings` and `_as_it_stands` read without an await in between, so no sensor can go away and no person can act between two reads; a manual plan set while a solve runs is not credited to it; the card's pins and arrays share one quarter when it turns inside the question.
- No leak: with fuse, capacity, pins, fire, stove, silent and off windows at once, a live solve writes only the parameters' caches, and four kinds of question write nothing in the record and move no store. Twin houses, one asked between and during its solves and one never, 20 pairs over 12 installs, commands sent to the pump in 13 of them: the same solves, published values, commands and stores. A leak planted on purpose is seen.
- The month: over all 73 installs of the covering array, each quiet and with 9 kW, a manual plan, a fire and a stove at once, no month's figure moved and a question for nothing cost 0 (1769.6 on main in the one install I ran there; at 075700fc9b the same probe moves three figures). The degree tiles' comparison house equals main's in six installs and five states.
- All 949 jobs of plan and questions over the 73 installs can be sent to the solve process, and none carries the entry's settings.
- The group's harness, main against here: `ask` 84 of 85 houses differ / 0; `answer` 7 of 12 move / 0; `plan` 85 of 85 equal; `month` 0 / 0; `stale` 1 / 0.
- Cooling (no fire, no stove, no source), blocked channels, mode off, economy, a slow computer's kept turn, a failed question's slot, `scenario_savings` and `scenario_offer` (take nothing from a solve), structure budgets (all lower).

## Compared with the first review, read after the above was written
- It alone, at 1b13ad5447, before my first head: an asked lowest room lowered by the clamped drop, and a manual plan of hours read as a month's. Both are right here by my own reading and probes. Also a note I did not have: away with no return inside the plan, a question that restates the lowest room is solved at it and not at the setback; 209.85 a month on main and here in my run. And one conflict when joining the repairs, and its mutants.
- I alone: findings 1 to 4, the five low ones, the covering array, the twin houses. Finding 3 is the class of its second one: it found the manual plan in the steady figure, I the house's load there and the plan, fire and load in the range's far end.

## Not read
The mutation ledger's entries beyond their names. No suite, no mutation run and no browser of mine. A day of 23 or 25 hours only by reading: plan and question share one grid function.

Left: nothing of this review is open and no finding is unsent. The five low findings are the fixer's to take or carry. A later head needs a read only where it changes `custom_components/`.
