# FOUND: live design review of R13-NZONE-VALVE-HOUSES, for the designer

Read against your spike at f7c62712ec (proof-a w0,w3; proof-b w1), main 33fe6194ce. No note was there to read at 01:08Z.
Marks: [rows] worked out from your own tables; [read] from the code; [probe] I am running it now.

1. **The three readings change today's plan in homes that control no room, and make some worse.** [rows] Same house, same
   schedule, only the readings put right (P all - P main): one room at 17, w1 177.8 -> 188.0 (+10.2); equal rooms, w1 211.4 -> 215.1
   (+3.7); sun, w3 +1.2. The learner and the curve shift serve every zone-group house behind a valve. A home that only has zones
   would get another plan from this group, and your base rule says it stays byte for byte the same. Say which it is: the readings act
   only in a controlled house's two solves, or the change for every valve house with groups is claimed by name and proven over all 84
   valve rows, P all against P main.
2. **With the same readings the law still loses in the sun house, 3 weathers of 3.** [rows] R all - P all: +3.54 (w0), +1.77 (w3),
   +19.05 (w1). R all - P main: +3.29, +2.92, +7.60. So better emitters do not cure it. recut-valve.txt section 2 found the same
   loss in the first plan, not in the ceilings (F - P +2.91, 8 of 9 weathers). Arm F is not in ARMS at 30 min. Run `F all` in the sun
   cell; if F carries it, the smaller shape is: behind a valve the accepted plan starts from today's plan, and the candidate must
   beat THAT, instead of a third attempt at better emitters.
3. **The pass rule hides repeated rises.** [rows] Equal rooms: R all - P main = +4.77, +0.45, -26.71. The mean reads -7.2 and clears;
   two weathers of three are worse. The contract (design.md, answers) says no row may get worse, and a repeatable rise above the
   floor counts. Report per weather, and call a cell clear only when no weather rises above the floor.
4. **The null pair is not a null.** [rows+code] Arm N is P with the tank 0.05 K warmer: a gift of heat. It reads below P in 15 rows of
   15 (-0.02 to -1.53). table.py then turns |N-P| into an allowed RISE of up to 1.5. Use the umbrella's own floor (today against
   today 0.00, no-op rule against today), or +0.05 and -0.05 K in pairs.
5. **"Within 0-4 % of the truth" is given by the harness, not learned.** [read, probe]
   a. `params()` asserts that the nameplate equals the plant's true emitters. In real homes the nameplate is 2.8 to 12 times too
      strong (r13-emitter-known, measured). b. The error is the same in every room (-15 % in all four), so the split is right before
      the first day; the learner's sd for rooms 1-3 ends at 0.57-0.75 against a prior of 0.70: it learned the total and nothing of
      the split. The group's promise is the split. c. The opening is read with the plant's own law, band and sensor. d. The sun handed
      to `_DayWindow` is the plant's own, per room. Owed rows: one emitter -40 %, one +50 % (your MODELS has them, out/ has none); the
      start as R13-EMITTER-KNOWN gives it; plant band 2 K and 0.1 K, thermostat head 1 K off the sensor; the sun's share wrong by half.
6. **The base moves under the proof.** [read] R13-EMITTER-KNOWN (approved, being built below you) removes
   `ThermalParameters.emitter_evidence` and `EmitterLearner.evidence`, and starts the learner at the weaker of the first figure and
   the nameplate. `held()` in valve_houses.py passes `emitter_evidence=`; on that base it raises, and every row is from another
   start. The rows must be made on that base, or the note says which row is re-run there and by whom.
7. **The valve's curve from its outlet has another owner, and no file in this group.** [read] `valve_store.observe_valve_shift` returns
   0.0 for a house with zone groups (valve_store.py:1259) and reads at most two rooms; `shifted_flow_set` applies a shift only while
   EVERY room is below target and drops it after 1 h. One room in the sun is over its target all afternoon: the normal state of your
   sun cell. The roster gives this group room_alloc, emitter_learning and zone_learning only. R13-EMITTER-KNOWN part 6 and
   R13-SEAM-LEARN-EVIDENCE edit the same function. Name one owner, the order, and the file.
8. **What stands in E8's place?** [read] The umbrella: "A setup is left out only where a physical condition the product can read says
   why." Needed per house, each with its sentence on the card: no outlet sensor (`_gate_reason`: nothing is learned, not even the
   day); no heat meter (only pump-off hours count); combi tank or a second heater (`_plan_stay_reason`: the plan does not take the
   learned figures); valve read only, valve written, valve set by hand; 35 l of tank; a bypassing slab; a bare lowered valve.
   Also E3: rooms with thermostats found open never stop calling, so their verdict is `always_calling`, never `separable`, and the
   small-open cell you clear is a house E3 does not let in. Say what the cell proves, or what lets it in.
9. **Ten days of history for every cell.** [read] A new install plans with the sd at the prior. If no bound on the learner gates the
   law ("main's 0.30 bound is not usable"), then the first ten days run on unlearned emitters behind a valve, which is the +17 and
   +20 you measured with main's readings. The note needs the rule for day 1 to 10, and a cell with WARM=0 and WARM=3.
