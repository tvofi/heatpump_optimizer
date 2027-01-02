Design review: approve 357080e8c33c512bb78bc9ccd649fd0fdb74716b


Own runs: `rv/` (scripts, `figures.txt`), on the designer's plant and, for the product's physics, 1813587dc4 with `hook.patch`. Predecessors read: 5a3ab747995a, 9bcb92555c79, 480e21cd3491, and newer wips e803a8d39c (emitter), fa44dd3477 (quick). The fixer may start after its three predecessors. No point below reaches a home before R13-NZONE-ACTUATION or R13-NZONE-FORM.

## The five changes
- Margin and worth, days that differ (11 houses, 10 five-day courses, a plan every 6 h, real money and comfort): mean -147, 1 of 110 worse by over 1; margin alone 3. Dearer, cheaper and one-off prices, an evening fire: none worse. Ten mixed days, 33 rows: none worse.
- **Lost:** thick slab, sun and then frost without sun: +28.5 of 612; planned every 2 h +28.7. Worth takes tomorrow to be like today. Part 1 with the margin alone loses the same, so this change is no step back. Emitter figure at 0.8: three rows, worst +51 of 925 (two sunny rooms).
- Wrong quick start: it costs up to 16.6 in its own plan (small emitter). Over two real days 8 houses lie between 3.0 better and 36 of 4659 (0.8 %) worse than after a whole start. Whole once a day is cautious and right. Later quick runs: 4 to 28 s on a Pi 4.
- Hot water, four further houses: quick 12 to 20 s, 0.05 to 0.14 worse than whole, 10.3 of 1255 with a small emitter.
- Nameplate too weak: the weaker figure is then too weak as well, and 0.5 of the truth costs up to 809 (`emit.txt`). Harmless in the shadow; the actuation's gate has to refuse it.

## Notes for the builder
- `nzone_start_uas` splits the first figure by heat loss and does not know an emitter's size. The spike split it by `emitter_share` (`house.py`, `ua_law`), so the "one small emitter" rows rest on a figure the product will not have. With the product's: -143, -156, -134, -262 become 0, -69, -6, 0; none worse. Say so beside the table, or take the group's `emitter_share` into the first figure.
  Carry: R13-NZONE-ROOM-LAW
- Quick solve: as built it takes the plan in hand and the best usual start (`few_starts`). Use that and drop the "only start" need: 9 to 41 s, two real days at most 9.5 of 6872 worse than from one start. Its design, point 6, says room ceilings stay whole; this note's figures and mine overrule that line.
  Carry: R13-NZONE-ROOM-LAW
- Side effects of a long run (`rv/gate.py`, by the code of fa44dd3477). (a) A run cut by the interval enters `gate.took`, and every price tile then goes "paced" for a day: keep the law out of `gate.slow`. (b) One worker serves all: a person's what-if, or a second pump's live solve, waits for the whole run, up to 212 s. End the run when either asks, or send it in parts. (c) A worker that fails sends `_await_optimize` and `_await_off_loop` to a thread in Home Assistant, and the first counts towards the live solve's three failures. Call `_await_process` and treat any failure as "no run".
  Carry: R13-NZONE-ROOM-LAW
- Publish before the run (`Turn.announce`), or the cycle's end waits for it. The six-hour block is spent when a run finishes, not when it starts; else a home that often asks for a refresh gets none.
  Carry: R13-NZONE-ROOM-LAW
- `SolveInputs.rooms` sits in the record that the live solve, the fuse question and the tiles read too. Only the law may read it; null control with a room chosen for all four. Say what a shortened record (`work_budget`) does: no run, with a reason.
  Carry: R13-NZONE-ROOM-LAW
- Kinds table: row 2 says "any tank", row 3 admits a tank without a valve. E8 decides: only the throttling valve excludes.
  Carry: R13-NZONE-ROOM-LAW
- `tests/room_plant.py`: add the course sun, sun, frost without sun, frost (`sun_goes` in `rv/mine.py`) as a listed loss that may only fall.
  Carry: R13-NZONE-ROOM-LAW

## What R13-NZONE-ACTUATION has to clear
- **Seven of ten, recommended:** keep it for the first write, unchanged. In ten mixed days 29 of 33 rows gain; 22 reach seven days, with the margin alone 25. So the stricter judge delays some homes and lets none in early. For staying use "none of ten", as the note says. Count a day only if a run finished on it and the emitter figure was already confirmed: a day judged on a guessed figure is no evidence. Show "no run" apart from "no gain".
  Carry: R13-NZONE-ACTUATION
- `emitter_unread` cannot be met as written. In a house without a valve the emitter learner stops (`no_valve`), so nobody reads the figure; and one supply temperature gives the house's sum, not each room's. Sum right, one room at half: worst +17.4 of 299, 4 of 132 worse; at double +4.7. decision: orchestrator: which group builds that reading. It does not hold this fixer.
  Carry: R13-NZONE-ACTUATION
- Clear the turning-weather loss before the first write, beside the wrong-model row. Seven of ten does not catch it: ceilings were taken on 4 of its 5 days.
  Carry: R13-NZONE-ACTUATION

Decided in the owner's place: nothing. Not run: the null control again (the designer's ran with the law off), 32 rooms whole, a real Pi; token count not reported here.
