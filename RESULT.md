Fix review: merge 729488a8b6c91804e7cd83cf39f4def17392c277

Base 33fe6194ce6a; the head merges into main at c28f5f7ed9 without a conflict (joined tree not run). No blocking finding.
Seat: no line, the script that prints it is not in the head's tree.
Docs: when a learnt valve shift begins; nothing on a screen, in a menu, list, default or name | valve, outlet, curve, shift, mixing in README.md, docs/, strings.json, en.json | none

**How measured.** The issue's `loop.py` and `unit.py` from `probe/pre-t-fix-r13-outlet-offset`, on both trees; I added restarts, lost readings and a thermometer whose error grows with the heat. 30 hours, -5 C outdoors, 0.24 kW/K, 5 kW, unless named. "Equal" means: the run's own readings through both rules gave the same shift at every cycle, and nothing else in production differs.

**The defect is gone.** Cost / Kh under 20 C / lowest shift, main then head:
- 2 K low 86.8 / 8.80 / -6.3, then 80.1 / 6.61 / -2.0 (right thermometer: 80.9 / 6.34). 3 K low in `smart_read`, and two zones on one valve: 81.6 / 14.97 / -9.9, then 79.9 / 7.05 / -3.0.
- 3 K low, tank 46 C, restart every 8 h: 82.1 / 15.96, then 76.5 / 6.00. 5 K low, no readings in hours 6 to 12: 94.1 / 15.61, then 92.5 / 4.97.
- Tank in tank, 3 K low: main stops heating, 60.02 Kh and room 15.4 C at the end; head 18.61 Kh (right thermometer 23.41).

**Null control holds.** Equal: right thermometer (one tank, tank in tank, slow pipe thermometer with 0.7 held, 72 hours at 30 and 15 minutes), no valve, 3 K high, valve 8 K lower with readings missing, in `smart_read`, two zones, tank limited to 41 C. `env_drift.py --all`: 57 scenarios, no drift. One valve per zone (zone groups) returns before the changed lines. Cooling: by reading only.

**Who ends worse.** By the code, whatever the head takes for mixing, main takes too; they differ only while the tank is under 2 K over the planned curve and the outlet is not over that curve.
- Note: a valve truly set lower, just after a restart. The shift is missing until the tank has moved 2 K. Three restarts in 30 h: 8 K lower 56.6 against 53.3, with the tank limited to 41 C 60.3 against 55.5; 6 K lower in mild weather 20.9 against 21.9. Kh under 20 C equal in all three. So about 1 to 1.6 in money a restart, no colder room. A tank that stood still would never teach it (learner alone, 39 C: 0 of 48 quarters, main 48); in the closed loops the tank always moved. The body's "in none of the closed loops did this show" holds only for its start at 30 C.
  Carry: dismissed: costs little, no comfort lost, and named in the body's limits
- Note: 2 K low in mild weather, confirmed: 1.44 Kh on main, 2.45 at head, 2.59 with a right thermometer; cost 26.8, 25.5, 25.7. That is 0.03 K on average over 30 hours and 0.08 K at the coldest: nobody would notice.
  Carry: dismissed: the same as a right thermometer gives
- Note: "an open valve shows the same gap at any tank temperature" (body, code comment) is not true of a clip-on thermometer that loses a share of its heat. With 20 % lost the head equals main and the fault stays: shift to -5.2, 84.0 against 80.9, 6.59 against 6.34 Kh. With 10 %: -1.3, harmless. No worse than main.
  Carry: dismissed: a remaining limit no worse than main, 4 % in money; the body should name it

**Mutants of mine** (`guard_pins.py`, then `features_model.py`). Killed: main's rule back; planned-curve condition dropped; grown-gap condition dropped; least gap replaced by the last, by the largest; curve margin doubled.
- Note: one survives, the 2 K margin on the curve removed (`curve <= tank`). In 12 pairs of valve and thermometer it gives the same lowest shift as the head.
  Carry: dismissed: no difference found that a check could pin

**Checks at this exact head, run here.** `entities.py` rc 0, 3533 checks; `doc_claims.py` rc 0, 493; `structure.py` passes, nothing re-recorded. VERSION, manifest, notes, golden and claim files untouched.

**Learnt heat loss falling to 0.64 with a right thermometer: a fault of the product, not of this change** (same readings, same shift on both rules).
- Note: confirmed, 0.635 after 72 h, and 0.59 with a cycle each 15 minutes, so the stand's half-hour mean is not the cause. Scene: `loop.py learn=12 hours=72 off=0`, floor heating behind the valve, no floor reading. The learnt emitter strength falls to 0.45 kW/K where the plant has 1.17, the slab is then held up to 2.9 K too cold, and the heat loss takes the blame. Controls: with the slab's reading 1.08 after 36 h (0.82 without), no valve 1.02 after 72 h. The emitter strength is as low with the slab's reading (0.51); why was not looked into.
  Carry: R13-LEARNER-LAWS
- Note: the body still has `@ISSUE@` for 5807.
  Carry: #5807
