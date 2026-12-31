Design review: approve 1670858cb9ec5a4a03851ffb8ce70f0845539301

# review-r13-help-page-v4

Read: what changed since `59620677ea2dcc8872d50afcf9adda8814984e2e`. Everything ran on v12.0.0, `d04c3bef186f3f4df0bc8d4eead12773a32b869c`. No production code, no pull request.

Both points of the last review are closed. I found nothing that would make a builder build something false. What is left are carries.

One decision is still the owner's: **who may read the page.** The note says so itself. The ruling must be quoted in it before a fixer is dispatched. I did not weigh it here.
Carry: R13-HELP-PAGE

## 1. A combi store with one sensor

| house, three stores each | what the page says |
|---|---|
| one zone and two, sensor at 48 °C | the reading as the hot water; the plan started from it |
| the same at a real 38 °C (my houses) | "38 °C" as the hot water |
| that sensor dead | "does not answer", never "none is set up"; `plan_dhw` Cannot tell |
| two zones, tank below the need | the known weakness is named; in one zone it is not |
| both sensors set, one dead, layered (my houses) | goes by the hot water sensor alone, as v12 does; a dead buffer sensor changes nothing |

`store_probes` chooses by what is **set up**, not by what answers. So the page and the program cannot disagree on which sensor counts. The need of 48 °C in the weakness test is planted: at the hour of my own 38 °C runs the plan needed no more.

## 2. Sensor back without a solve, and after a restart

- Sensor dead, solve, sensor back, publish: Cannot tell, for house, lower floor, tank and the single sensor. The same after a solve that fails. Fine after the next plan. (The designer's part 4, run again.)
- After a restart (five houses, before any reading, and with readings but no plan): both plan rows say there is no plan to judge, or that the house has no tank. No Fine.
- After a reload the start is gone too, since the pipeline is made anew. That is by reading; the designer's test plants the missing start.

## 3. Where the start lives, and who writes it

**No, a plan cannot be accepted without it.** `HubWriteBuffer.commit` is the only place in the package that writes `hub.result`, and it has one caller, `_plan_and_commit`. With the start as an argument of `commit`, both land in one statement. `fail` and `hand_over` leave the plan alone. I ran a solve that is thrown away because the entry unloads: old plan and old start both stay.
Some tests set `hub.result` directly. They get no start, so the page says there is no plan: the safe side.

One narrow gap, which I could only bring about by force:

- `_update_current_state` publishes the new state (line 4352) and stores the health record 55 lines later (4407), with an `await` between them. A solve squeezed in there starts from a calculated temperature and records "read": I got a false Fine in both plan rows (`harness/race.py`).
- In `auto` and `economy` nothing in the package does that: every solve runs inside the cycle or after it. "Optimize now" in a fixed mode solves outside the cycle, but there the page judges no plan.
- Cheap cure in step 1: store the health record together with the state, before that `await`.
  Carry: R13-HELP-PAGE

## 4. What the shortening lost

No rule that decides a result is gone. The missing reasons and rules below stand in version 3, and partly in `spike/`. The fixer should take them from there:

- **What the letters A to K mean.** `rows.md` and the note use them; the legend is now only in `spike/page.py`. Let `table.py` print it.
  Carry: R13-HELP-PAGE
- **Step 1 goes before part 3 of `design/r13-per-room-r5`**, since both change `config_flow.py`. The new text names only `coordinator.py`.
  Carry: R13-HELP-PAGE
- **A test derives `SETTINGS_ONLY`** by running every rule on an empty history. The note still names the set as a mutation target, but not how it is held true.
  Carry: R13-HELP-PAGE
- Smaller: numbers are rounded to two decimals where a part is made; `notices` lists only those no other row stands for; `learned` gets no new key, and why. The first I did not look up in `spike/`; the other two are there.
  Carry: R13-HELP-PAGE

## Small things

- Before the first reading after a start, `hot_water` says "The tank sensor does not answer". It has not been asked yet. `sensors` has the right words: "Not read since the start."
  Carry: R13-HELP-PAGE
- After a reload, the row `plan` can say "Made 10 min ago" while the two plan rows say no plan has been made since the start. Both are true, but read together they puzzle. One clause would do: "none since the program was last loaded". By reading, not run.
  Carry: R13-HELP-PAGE
- The spike needs the v12 tree as its argument. The design branch itself carries an older package (11.3.5), and every script crashes on that.
  Carry: R13-HELP-PAGE

## Tests run here

`test_v3.py` passes, and its five mutants each fail on a check, not on a crash. `test_page.py` passes, and its three mutants fail the same way.

## Not done

Test houses, not homes. The structure ratchet of the designer's trial was not run again; the budget figures are theirs. The design branches of the neighbours were not compared line by line. The red history was not read: there is no pull request.
