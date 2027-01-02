Design done: 31558c940bf278e54fcb8641c410d522bb61e286
# R13-HYBRID-SOURCE: who makes the hot water, one answer
Note: `design.md` on `refs/heads/design/r13-hybrid-source`; the prototype, its probes and their output are under `spike/`. Base `ec1084575a6c`, the hot-water step in progress. The step pass has no branch yet; section 7 names what to re-read when it has one.

**The design.** Once a cycle `hybrid_source.py` answers "does the other source make the hot water now", from the option, the season switch and the measured tank. The plan, the comparison without the optimizer, the what-if and the pump arbiter all read that answer. It is yes only while the tank's own sensor reads the hot-water minimum or more; one reading up to 3 K under it is let pass, the next is not. Below that, with no sensor, or when the pump is seen heating the tank by itself, the pump makes the water as today. The disinfection cycle stays the pump's.

**Measured** (base, prototype)
- #5164's harness, pump's hot water a day, tank at 45, 50, 54 C: 5.21, 4.64, 4.10 kWh to 0. Option off, source unavailable, tank under its minimum: unchanged.
- #5170's harness, one house in four wood layouts, both probes at 24 C: 3 of 4 layouts read "none", now 0.
- 24 kinds of house: the 11 compared that answer no are the same to the last byte of the payload, two new keys aside; the 10 that answer yes plan 0 kWh.
- Through the real coordinator: tank 52, 47, 44 C plans 0, 0, 5.59 kWh, then today's plan until the source is seen at work again.
- Architecture score 0.0000, every structure row within its budget, both before the live review; after it the structure table was run again, the score was not.
- A burner that needs minutes to start, 30 days: trusted 0.49 to 0.81, 0.70 to 0.87 and 0.89 to 1.00 of the time (hand-back on the first short reading, and now).

**The live reviewer's eight objections** are answered in section 9: all taken, the first with a limit.

**#5170 can ship first, alone**, from `main`: the advisor gets the mean of its two probes instead of the thermal state; three files, two tests (section 7).

**Decided in the owner's place**
- The pump takes the tank back below the hot-water minimum at every hour, also between use windows. Reason: no house may be worse off, and the pump then still has the cheap hours before the next window.
- After one such fall the pump keeps the hot water until the source has been seen lifting the tank by itself from above the minimum, or the season switch has been off and on. Reason: a boiler that is out, or one set too low, would otherwise leave the house short again and again.
- One reading up to 3 K under the minimum is not yet "below need"; the second in a row, or a deeper one, is. Reason: a burner needs minutes to start, and a healthy boiler's tank would go back to the pump for an ordinary dip. Cost: about 1 K h once in a house whose boiler is out.
- One fall to the minimum is accepted when a source stops (0 to 2.1 K h under 45 C, once). Reason: nobody can know before the tank falls, and taking it back 3 K earlier did not help.
- On a combi tank the option takes no duty from the pump. Reason: one store holds room heat and hot water, so nobody can tell who warmed it.
- No saving is claimed for hot water the source makes, and its fuel is not counted. The ruling of 4 November for the wood coil is not touched: there the saving pays for the wood. Reason: this fuel is booked nowhere, and its whole cost would read as money saved.
- Hygiene stays the pump's; Off, Comfort and Boost hand the tank to the pump as today; with no probe reading the wood advisor says it waits for the tank instead of "none".

**Open points:** a source that holds the tank within 3 K (district heat) stays handed back after one failure until the season switch or a restart; free solar power does not go into a tank the source holds; a source that starts at the minimum itself (45 to 50 C) goes back to the pump within days and stays there, as today; until then its hot water is colder than today (1.54 to 2.29 K h a day under 45 C), so the option's text asks for a start 3 K above the minimum; a pump whose charge no entity shows still passes for the source.
**Not measured:** the repository's suites on the prototype; #5170's harness beyond one plant (8 of its 48 cells); a real Home Assistant. The coordinator's track and the 44 C house were measured with the rule before the live review. Designed but not prototyped: the charge flag on the duty record, the fuse advisor's skip, who asked for a charge, the advisor's wait without a reading, the log line, the silent set-point advice.
