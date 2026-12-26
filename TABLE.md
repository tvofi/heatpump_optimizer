# Rows with a disinfection cycle due, on the trees of round 6

One life per cell, of dev/audit/harnesses/disinfection_guarded.py with the real LegionellaGuard. Row 413 is due in 28 h and lives 60 h, the others
are due in 8 h and live 48 h. No room was under its minimum in any life. `even` is the bill less the heat the stores, floors and rooms gained, priced
by what the pump would pay to make it again (the life's mean price, the hot-water COP at the mean outdoor temperature and the store's last one).

| row | tree | credited, h | tries given up | held, h | store peak, C | hot water short, K*h | rooms over, K*h | kWh | bill | even |
|---|---|---|---|---|---|---|---|---|---|---|
| 413 | v11.2.0 | never | 2 | 0.0 | 57.52 | 20.59 | 0.0 | 121.9 | 110.19 | 104.24 |
| 413 | D2 alone | 25.25 | 0 | 0.0 | 60.0 | 0.01 | 0.0 | 101.5 | 111.19 | 109.17 |
| 413 | D2 with this group, rules of round 5 | 23.5 | 0 | 0.5 | 60.0 | 0.01 | 0.0 | 102.0 | 113.41 | 111.65 |
| 301 | v11.2.0 | never | 2 | 0.0 | 56.7 | 84.5 | 0.0 | 202.3 | 328.34 | 258.72 |
| 301 | D2 alone | 14.25 | 0 | 0.0 | 60.0 | 36.31 | 0.22 | 253.3 | 419.3 | 355.88 |
| 301 | D2 with this group, rules of round 5 | 12.5 | 0 | 7.25 | 59.72 | 13.14 | 0.22 | 305.1 | 506.42 | 443.0 |
| 301 | D2 with this group, first cut of round 6 (dropped) | 14.5 | 0 | 1.75 | 59.78 | 36.31 | 0.22 | 254.2 | 420.69 | 357.27 |
| 53 | v11.2.0 | never | 2 | 0.0 | 56.7 | 84.5 | 0.0 | 202.3 | 328.34 | 258.72 |
| 53 | D2 alone | 14.25 | 0 | 0.0 | 60.0 | 36.31 | 0.22 | 253.3 | 419.3 | 355.88 |
| 53 | D2 with this group, rules of round 5 | 12.5 | 0 | 7.25 | 59.72 | 13.14 | 0.22 | 305.1 | 506.42 | 443.0 |
| 165 | v11.2.0 | 4.75 | 0 | 0.0 | 63.04 | 17.65 | 0.0 | 95.3 | 89.63 | 83.12 |
| 165 | D2 alone | 1.25 | 0 | 0.0 | 60.0 | 0.01 | 0.0 | 84.0 | 94.5 | 90.58 |
| 165 | D2 with this group, rules of round 5 | 1.0 | 0 | 0.75 | 59.77 | 0.01 | 0.0 | 84.1 | 95.57 | 91.71 |
| 853 | v11.2.0 | never | 2 | 0.0 | 53.96 | 52.83 | 291.5 | 201.6 | 273.39 | 118.92 |
| 853 | D2 alone | never | 2 | 0.0 | 53.96 | 52.91 | 291.27 | 201.6 | 273.34 | 118.89 |
| 853 | D2 with this group, rules of round 5 | never | 1 | 1.0 | 50.0 | 70.81 | 219.17 | 166.1 | 225.91 | 124.34 |

Trees: v11.2.0 fa4cebecc866c65898c444af7b823637e8886d04; D2 ca2af75a9dacc7068d1746f81383be35eba31db9; the group's head
0a477715245e54be7e549f284d8e42e5744c7806 joined with both (rules of round 5).

What the rows say:

- Rows 413, 301, 53 and 165: D2 alone finishes every cycle that is asked for, and misses less hot water than v11.2.0. In 301 and 53 its bill is
  higher; v11.2.0 leaves the tap short by more than twice as much there and disinfects nothing. In 413 and 165 it is higher by 5 and 7.
- Row 853 is credited on no tree. The rules of round 5 made it miss 18 K*h more hot water than v11.2.0.
- The rules of round 5 cost 87 more than D2 alone in 301 and 53 (`even`), with 23 K*h less hot water missed; their cycle opened 7 h earlier.
- Rows 301 and 53 give the same life on every tree: one measurement, not two.

## After the ruling of 26 December: no row worse than on D2 alone

The first cut of round 6 sent any plan that did not show the cycle back without one. Row 853 then missed 72.05 K*h over 48 h, against 52.91 on D2,
so that cut was dropped. Now D2's plan ships as it is, and only a cycle the plan shows is held. Production code 24a4ee00164a54f394c85775ec9e2f30f91d1a51,
on D2 ca2af75a. Shorter lives, as asked:

| row, life | tree | credited, h | held, h | hot water short, K*h | bill | even |
|---|---|---|---|---|---|---|
| 853, 10 h | D2 alone | never | 0.0 | 27.88 | 59.13 | 22.39 |
| 853, 10 h | D2 with this group | never | 0.0 | 27.88 | 59.13 | 22.39 |
| 413, due in 4 h, 12 h | D2 alone | 1.25 | 0.0 | 0.0 | 21.33 | 20.37 |
| 413, due in 4 h, 12 h | D2 with this group | 1.25 | 0.75 | 0.0 | 21.53 | 20.57 |
| 301, 16 h | D2 alone | 14.25 | 0.0 | 31.52 | 143.02 | 92.91 |
| 301, 16 h | D2 with this group | 14.25 | 1.75 | 31.52 | 143.34 | 93.23 |

Noise: on v11.2.0 the 48 h life of row 853 with every price moved by up to a millionth misses 56.98 K*h instead of 52.83, and `even` is 138.95 instead
of 118.92.

With the disinfection off, row 853 misses 117.12 K*h on v11.2.0 and 117.3 on D2: what the failed tries heat reaches the tap.
