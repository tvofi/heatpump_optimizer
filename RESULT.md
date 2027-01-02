Design review: revise 0a9239dd91cdf1a2a66cbe59af80e93491d1c706 class-open

**One blocking point** (design.md:40-42, B10; table 78-85). The very-cold rule leaves the failure as it is. It lowers fewer rooms, but each room still lowered freezes: -8.9 C shut and -2.9 C at 25 % in the note, **-18 and -12 C** in my own model (inner wall, door shut, -25 C). The owner allowed stricter limits in extreme cold, and the table needs them. Its reason for -5 C holds for 13 % of the heat only; a shut room ends at -5.0 C there. **Fix wanted:** in very cold weather no unproven open-or-shut valve is lowered, and no position valve stands under 75 %. At -25 C the coldest room is then 4.5 C, at -15 C 7.9. Cost a year: open-or-shut 52.6 -> 44.7 % of today's cost plus discomfort saved, equal percentage 50.4 -> 49.9, linear 44.5 -> 40.3. Lines 42, 87 and the two warnings follow.
decision: owner: where that limit starts. -5 C does **not** meet "no room under 5 C"; +5 C for open-or-shut and +2 C for 25 % do, in steady weather.

| my model, last order 6 K low, 14 days; one room, door open / shut with inner wall / no warm neighbour | -25 | -15 | -5 | 0 | 5 C | 5 C is kept from (one to all rooms) |
|---|---|---|---|---|---|---|
| shut | -2 / -18 / -25 | 3 / -10 / -15 | 7 / -2 / -5 | 10 / 3 / 0 | 12 / 7 / 5 | **+5 C** |
| equal percentage, 25 % | 1 / -12 / -17 | 5 / -5 / -9 | 9 / 2 / -1 | 11 / 6 / 4 | 13 / 9 / 8 | **+2 C** |
| linear, 25 % | 8 / 1 / -1 | 10 / 6 / 4 | 13 / 10 / 9 | 14 / 12 / 11 | 15 / 14 / 13 | -12 C |

- **Smallest rule that holds in all of them:** every valve keeps 40 % of its flow (linear 39 %, equal percentage 76 % open), and open-or-shut valves only when proven. Left of the yearly gain with 75 % always: equal percentage 40 of 50, linear 13 of 45, unproven 0, proven all 53. By outdoor limit instead: unproven from +5 C 9 of 53; 25 % from +2 C, else 75 %: 45 of 50 and 25 of 45.
- **No outdoor limit ends it:** the weather turns after the crash. Ten real Stockholm years, door shut with inner wall, crashes that bring a shut room under 5 C within 3 / 7 / 14 days: limit -5 C 24 / 43 / 53 %, +5 C 1 / 4 / 11 %, +8 C 0 / 0 / 3 %. At 25 % equal percentage and -5 C: 4 / 18 / 32 %. Never under 75 %: none (8.3 C).
- **Simpler ways.** Only the device can end it. Home Assistant's valve actions carry no duration. Found in documents: Shelly `toggle_after` in the order or `auto_off`, Zigbee `on_time` where the relay takes it, KNX heating actuators that go to a set percentage when orders stop (Gira, Hager, ABB); users report Eurotronic valves going back to their own control. "The last order is always open" works only as such a timer. A release before a planned stop is in the note (29 % told within 10 s) and does nothing in a crash.
- **Points 6 and 8:** keep one rule, 25 % for all. Over the year it pays for both kinds (equal percentage 51 against 45 at 75 %, linear 45 against 13, same plan figure); with equal percentage valves it loses in the small-emitter house (3 against 7) and in the two houses of point 8 (+20.2 against +13.4, +8.4 against +2.7). That is no reason for a table of cases: the first of the two is already carried to the room law.
- **Null control:** holds. His `null` (28 houses) and `hold` tables came out byte for byte the same here.

Notes for the fixer
- B6 tests open-or-shut valves only. A position valve or floor actuator that opens by itself when orders stop should be able to pass it too, battery or not. Carry: R13-NZONE-BARE-VALVES (item rbv-own-fallback)
- Going down in steps, 75, 50, 25 %, each after an hour and only while the room is still too warm: an equal percentage valve stands at its lowest in 8 % of the hours instead of 42 (sun, light, -5 C), crash 7.7 C instead of 5.1, year 49 instead of 51; linear 36 instead of 45. Worse houses: +20.2 -> +19.1, +8.4 -> +6.6. Carry: dismissed: costs linear valves a fifth of the gain
- The room law's note makes a bare valve a kind in `openings` (`room_alloc.py`); this note does not name it among what to re-read. Carry: R13-NZONE-BARE-VALVES (item rbv-openings)

Limits: gains are his plant's, laid over Stockholm days; the room wanted at 17 C carries most. My rooms: no sun or people, four emitters. Third note: by the contract the designer now re-cuts.
