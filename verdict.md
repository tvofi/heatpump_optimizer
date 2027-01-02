Design review: approve 1bbc86ef015c27355adc8f8f985f67884c9c477e


Read at that head; prototype on its own base (`c4e55564b1c1` joined with `33fe6194ce`), my scripts in `scripts/`. The three other notes stand at the heads `replaces.md` names, its quotes of them are there: they may be brought up to this note. The shape holds. Notes 1 and 2 would leave a home cold if built like the prototype; each cure is one to three lines, tried (`cure.patch`), and changes no shape, so they are the builder's first failing tests and not a revise.

## Answers
1. **One row per kind: yes.** Pause, a room's wish and hot water by a time ran as added rows with a reader each; nothing that ends, times, stores or loads was touched.
2. **Two people, contradicting kinds** (run, saves that yield, both orders, 14 pairs): the later press stands within a kind, kinds stand side by side, record and disk agree each time, nothing raised. Pause wins over boost, Away, and Comfort chosen in it; Off chosen in it stays Off.
3. **A plan let go, over a reload:** the rule is enough for the pump (nothing was written from the old plan), not for the rest: note 3.
4. **Price outage**, 13 houses by 3 starts at -15 C: given back at 120 min, where the plan had the switch off 150 (on at 120, mode and flow at the next pass). Given back is a flow of 35 C (no weather curve set) against up to 55 held until then, 35 also where the owner had 22: the same as under a failing solver today, but not "what its owner had set", as the note says. Without heat: notes 1 and 2.
5. **Pause against Off by hand:** the same after the press, a restart and a reload, with and without a room sensor, with the frost hold, with a switch only. Over while down, in an outage or with a failing solver: the pump stays given back.
6. **v12.0.0, here, back, forward**, pump and holds carried along, 7 asks: as the base does at every step but for what the note names (Away off on v12.0.0; Off knows of Away; the pump's cap). One exception: note 4.
7. **Nobody pressed anything:** 31 further houses and days (cooling, two zones, valve, frequency, space pump, presence, stove, modes in turn, reload, restart, failing solver), 7 steps each: every value, entity, write and stored document the same but `_boost` and `_away`, now written once. With the cure too.
8. **Tests.** `features_plan.py` and `features.py` over the adapter: all 709 and 6440 of 6452 pass, to the end (base: all). None of the 12 is a fault in a home: the note names five, n5 one, n6 the rest.
9. **Structure: the payment is real.** Built (`payment.patch`): class 13934 of 13936, module 16624 of 16625, kept names 33 of 33. `max_class_loc` was over too (+17, not in the note), now 5436 of 5438. It needs the two functions handed values, not the coordinator (private reach is at 0), and `Wishes.mode` renamed. `away.resolve` need not move. Score as the note says, +0.568; `coord_footprint` stays 2094.

## Notes for the builder
- **n1. Comfort or Boost chosen, Away ends while no price covers now: the power switch stays off until prices return** (300 min run at -15 C; by the clock, by hand, by presence, 6 of 6; base: on). `_plan_let_go` asks for a solving mode first, so `void` is not heard, and presence owes no plan. The note's own rule (1, `void`) is right. Cure: `void` counts in every mode, and a change of the mode in force owes a plan: on within 30 min, 6 of 6. It also cures Comfort chosen by hand in an outage, which leaves the pump off today.
  Carry: R13-TIMED-WISH
- **n2. Frost hold (on by default), plan idle as the plan goes stale: the pump stays on at 20 C flow and is never given back** (420 min, the room put down to 13.7 C; no price or failing solver; base alike, so it is in homes today). `frost_holding` is only cleared by a write that no longer comes. Cure: letting the plan go ends the hold: given back at 120 min.
  Carry: R13-TIMED-WISH
- **n3.** After Away ended in an outage a reload refuses the old plan, and then the entry is not set up until a price comes (base: it is). Hand the plan over marked void, so the new runtime starts with `void`, instead of refusing it; not tried. Test both, and a reload under a failing solver, where the old plan reads as fresh.
  Carry: R13-TIMED-WISH
- **n4.** v12.0.0 cuts a stored end more than 8 h ahead to 8 h and saves that: Away until 18 January came back as until 21:17 the same day, a room's wish too. Write a later kind's end so that v12.0.0 does not read it as a time, or say it in the release note.
  Carry: R13-TIMED-WISH
- **n5.** A restored Boost mode is told to the learners at the first cycle's Away step, after that cycle's reads; `features.py` pins it at load. No difference seen in a restart in Boost; tell it at load.
  Carry: R13-TIMED-WISH
- **n6.** `features.py` checks to change beyond the note's list: overlay called straight on a boost already over (4), a return that lapses in `_resolve_away` (1), `_restore_settle` alone paying an end (1), `persist` returning a bool (1), doubles without `tasks` or `return_iso` (2).
  Carry: R13-TIMED-WISH
- **n7.** The cure's two lines in `coordinator.py` use up the payment's margin: put the hold's end in `frost_hold.py`, its one writer.
  Carry: R13-TIMED-WISH

## Decided in the owner's place
- In an outage a fixed mode is given back like a solving one (n1): the pump's own control heats, the optimizer has nothing newer. The note's three stand.

Not run: a real Home Assistant, goldens, mypy, zone groups beyond the earlier review's, `features_actuation.py` whole.
