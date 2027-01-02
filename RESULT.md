Fix review: request-changes fc2b9c5826e3a16818600dc91b0724d2dd68744d
Seat: 733ef74d89dd
R13-HELP-PAGE step 1. Four points, each a sentence a user reads that is not true. All sit in help_checks.py, and none needs a new design. The rest holds.

Blocking (probes of this review on the finder's houses.py, real coordinator cycles; only B3's ledger rows were planted)
B1. While updates fail, two rows still state the past as the present. The updates failed as the product's do: reads run, then UpdateFailed, for 5 h.
  a. `holds`: after a real early stop, room now 17.5 °C, symptom a: Look here "Stopped early: the room is warmer than planned." `cut_this_cycle` is cleared only by a cycle that gets past its reads.
  b. `sensors`: indoor sensor silent in the last good cycle, read as 21.0 °C in every failing one: Look here "Indoor temperature sensor: unavailable." The same for a room thermometer. tests/help_checks.py:471 pins this, so that check must change; `src.health` has the live reading. The body says no row does this. Carry: R13-HELP-PAGE
B2. `holds_frost_no_reading`: no outdoor sensor set up, the forecast read cold, then was lost: "Kept on to protect it: the outdoor sensor does not answer." There is none to answer (the finder's point 12, other sensor). Carry: R13-HELP-PAGE
B3. `obeyed` looks for "unmeasured" alone. 2 steps delivered and 94 device-fault, frost-hold, incomplete or baseline: Fine "Yes, in 2 of the last 96 steps." The finder's note 16 is closed for one verdict of five. Carry: R13-HELP-PAGE
B4. `run_pump` in Comfort, first refresh after a restart, 0 commands sent, symptom k: Fine "Yes, through the power switch." B7 was mended for the solving modes only (`proof = ... if solving else ()`). Carry: R13-HELP-PAGE

Notes
N1. Comfort with no plan since the start: `your_choice` says "This was not read, so nothing can be said." four times in a row. Carry: R13-HELP-PAGE
N2. No prices since the start, no failed update: `plan` says "The first can take some minutes", and none comes. Belongs with step 3's price row. Carry: R13-HELP-PAGE
N3. A cycle that hangs is no failed update: after 5 h `rooms` shows the old temperature, `sensors` and `your_choice` stay Fine; only `run_pump` and `plan` tell. Carry: R13-HELP-PAGE
N4. da `run_pump_off` says "Slukket"; the mode's state, and the next row, say "Fra". sv `obeyed_delivered_part` can be read as "none of the others could be judged". Carry: R13-HELP-PAGE

What held
- Finder's 21 points: probe.py rerun here, adapted to the new arguments. Each case it drives is mended but for B3 and B4; its point 20 (translations) was checked by reading the changed texts.
- Houses: one zone, two zones, zone groups, valve, separate and combi tank, no outdoor sensor, no prices, no room or tank sensor, each mode: no other false answer found.
- Who sees what: 33 houses, 5 symptoms, 6 languages: a member gets no entity id, room name, fault text or past time. Null: the same run as administrator shows them. `troubleshoot` without a user answers as to a member; the options page is the administrator's.
- Languages: 210 texts in each of six, same placeholders, no raw key, hole or cut text in those 33 houses. Null: one text removed is found 48 times.
- Null control, against 0b422d248b: 10 houses, 2 cycles: payload equal but for solve_time_ms, service calls equal; loop calls +39 in the two cycle_lane rows compared (limit 63; RESULT.md names the 63, BODY.md does not).
- Mutation: the body's three breaks turn 3, 3 and 3 checks red; `_after_failure` taken out, 1.
- Whole at this head: help_checks 0, 52 passed. features_surface 0, 1429. config_flow_steps 0, 1448. doc_claims 0, 493. env_drift --all 0, 57 scenarios, none unclaimed. entities 1, 1 of 3529: main's D16.md cap, as the body says. structure 2, three rows better. VERSION and notes untouched.
Docs: new page, action, 17 services, 31 pages | troubleshoot, not as expected, services | none false

Join with main f87089d86e: one conflict, tests/features_surface.py, a blank line before the removal's block: keep the block once. Keep one `config_flow` claim that names both changes, and both sides of closures.json. Re-record structure.py, and the closures. On the joined tree help_checks and config_flow_steps pass and policy_lint has 0 errors, so the entities red should go; entities was not run there, and doc_claims did not finish in my 230 s.
Not done: gate, closures, archscore, red history.
