Design ready: 3285ed1a4c65599915e46b0265ed339fcda7f661

**For the owner:** with these limits a room with its door shut stays at 5 C or above after one crash in steady weather (4.7 at -25 C). It can still freeze when the weather turns cold afterwards: coldest in ten Stockholm years -8.4 C behind a shut valve, -6.2 C behind one at 25 %. No outdoor limit ends that; a valve proven to open by itself does.

Group R13-NZONE-BARE-VALVES, round 4, from 0a9239dd91cd. The review's blocking point is taken: in the cold no unproven open-or-shut valve is lowered and no position valve stands under 75 %. The -5 C rule with half of the rooms is gone. The two numbers stand in one place, `LOWER_FROM_C`.

| unproven valve, door shut, inner wall | steady at its limit, 1 / 3 / 14 days, C | weather turns: coldest within 3 / 7 / 14 days, C | crashes, valve lowered, that end under 5 C, % | gain a year, % (round 3; proven) |
|---|---|---|---|---|
| open or shut, +5 C, half shut | 10.8 / 7.3 / 6.3 | 2.9 / -8.4 / -8.4 | 0.7 / 5.7 / 14.1 | 9.6 (52.6; 52.8) |
| equal percentage, 25 % from +2 C, all rooms | 10.0 / 6.2 / 5.1 | 2.8 / -6.1 / -6.2 | 1.3 / 12.6 / 21.8 | 45.2 (50.4; 50.6) |
| linear, the same | 13.9 / 12.1 / 11.7 | 10.0 / 5.3 / 5.3 | 0 | 24.9 (44.5; 44.8) |
| any at 75 %, any weather | 8.0 / 5.2 / 4.7 at -25 C | 8.7 / 8.5 / 8.5 | 0 | |

1. An unproven open-or-shut valve keeps a fifth of its gain, and most of that is the room wanted at 17 C (3.7 without it). The form should offer the test first. Carry: R13-NZONE-BARE-FORM
2. Position valves and floor actuators can be proven too. Carry: R13-NZONE-BARE-VALVES (item rbv-own-fallback)
3. `openings` does not change: a bare valve becomes an open or a closed room before the call. The fixer's branch has it in `room_law.py`, not `room_alloc.py`; that file joins this group's hot files. Carry: R13-NZONE-BARE-VALVES (item rbv-openings)
4. The house short of heat with one thick slab: +7.8 a day of 158 (was +20.2; thermostats +11.1); proven valves still up to +20.2. Carry: R13-NZONE-ROOM-LAW (item rbv-slab)
5. Null control: 28 houses without bare valves, and 4000 random calls of `openings`, the same to the last bit. Carry: dismissed: nothing left to do
6. Decided in the owner's place: a battery valve can be proven while it reports 20 % or more; 75 % counts as open in the test; a stale forecast counts as none. Carry: R13-NZONE-BARE-VALVES
7. Not proven: the change from mild to cold was not run on the plant, and the forecast was taken as perfect. Carry: R13-NZONE-BARE-VALVES
8. 3349 words (round 3: 4410), still over two pages: two tables, three texts for the person. Carry: dismissed: the brief asks for each of them
