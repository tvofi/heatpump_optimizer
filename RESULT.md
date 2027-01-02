Design review: approve 3285ed1a4c65599915e46b0265ed339fcda7f661

decision: owner: which row of table 2 is built. No fixer starts before that ruling. **His figures are right, but they hide the season:** 70 % of the allowed crashes of the shut valve, and half of those at 25 %, fall in May to September, when almost no room goes under 5 C.

| 1. crash while lowering is allowed; door shut, inner wall | under 5 C within 3 / 7 / 14 days, % | under 0 C, % | coldest, C | October to April: under 5 C, % |
|---|---|---|---|---|
| open or shut, from +5 C: one room / **half the rooms** | 0.6 / 4.1 / 12.0; **0.6 / 5.6 / 14.1** | 0 / 0.3 / 1.3; 0 / 0.5 / 2.1 | -7.0; -8.3 | half: 2 / 19 / **45** |
| equal percentage, 25 % from +2 C: one / **all** | 0 / 3.9 / 12.5; **1.1 / 12.5 / 21.9** | 0 / 0.2 / 0.8; 0 / 0.6 / 2.2 | -2.8; -6.1 | all: 2 / 25 / **45** |

Why they differ: the former 1 / 4 / 11 % is one room; his 14.1 % is half the rooms, his 21.8 % all. Both right. November to March 83 and 78 % in 14 days. If frost comes within a week: 70 and 56 % in that week.

| 2. unproven valves | under 5 C in 7 / 14 days, % | coldest, C | the same, forecast 3 K too warm | yearly gain, %: open-or-shut / equal percentage / linear |
|---|---|---|---|---|
| as designed, 24 h ahead | shut 5.6 / 14.1; 25 % 12.5 / 21.9 | -8.3; -6.1 | 13.6 / 24.6; 20.6 / 30.7 | 9.6 / 45.2 / 24.9 |
| **7 days ahead** | shut 0 / 2.1; 25 % 0 / 4.5 | 2.8; 0.2 | 0.4 / 6.8; 0.8 / 11.2 | 3.4 / 42.7 / 19.0 |
| 40 % flow always, open-or-shut unused | 0 / 0 | 9.0 | no forecast used | 0 / 33 to 38 / 33 to 38 if the curve is known, else 13 |

My advice: 7 days ahead. It costs position valves 2.5 to 6 points and ends the first week's cold rooms. design.md:147 refuses it because it "took the whole gain": not true at these limits. It needs a forecast that long: the code asks for hourly rows only, and a shorter one counts as cold. Carry: R13-NZONE-BARE-VALVES (item rbv-ahead)
3. **Mild to cold on his plant** (`change.out`; four houses, a made fall of 14 K and a real Stockholm week): while we run, no room gets over 0.2 K colder than with today's code, forecast right or 3 K too warm, and the rule still beats today in all 24 cases. After a crash, coldest in 7 days: shut 2.5 C, equal percentage 5.2, linear 10.8. Not run: B3's limit for each step of the plan.
4. One rule for all houses: yes. The two limits stand in `LOWER_FROM_C` only. Without bare valves: 28 houses and 4000 random calls of `openings`, rerun here, the same to the last bit. Texts: one sentence is untrue, first note.

Notes for the fixer
- design.md:122 and 129: "When the weather turned cold afterwards, about one room in eight / seventeen" is the share of all crashes, summer included. Write: "When it froze outdoors within a week, more than half of such rooms (open-or-shut: about seven in ten) were below 5 °C in that week"; new figures if the owner picks another row. Carry: R13-NZONE-BARE-VALVES (item rbv-words-frost)
- The simulated figures in the words depend on the two limits too: a test ties them together. Carry: R13-NZONE-BARE-VALVES (item rbv-words-numbers)
- The words should say that a wrong forecast makes it worse. Carry: R13-NZONE-BARE-VALVES (item rbv-words-forecast)
- A test for the change from mild to cold, with a forecast 3 K too warm. Carry: R13-NZONE-BARE-VALVES (item rbv-turn-test)

Limits: one house model, one town, perfect or evenly wrong forecasts; a light house is worse (16.5 and 28.5 % in 14 days), a heavy one better (9.2 and 16.6). Yearly gains are his plant's rows laid over Stockholm days.
