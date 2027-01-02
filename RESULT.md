Design review: approve 8c7c8e0912835851806e6505d922fbb642552a33
Basis: commit 2's one line, and commits 1, 3 and 4 of the prototype (its refused arm `one` left out, which no longer applies), run by this seat on SOLVE-RECORD's newest head 393ba9020c. Rows and scripts in `runs/`. Nothing blocks; no decision is open.
**The two blocking points: answered**
1. The line is `np.minimum(comfort_targets, DEFAULT_COMFORT_TEMP_DAY)`, at the one place the band is made; the day-step test and its exceptions are gone. Six cells of my own (2z 35 l dhw cold; 2z 500 l set valve dhw moderate; 2z 500 l valve dhw on a peak-tariff day; 2z direct slab cold; 1z 500 l dhw moderate; 3 groups dhw cold): at 19.5, 20, 21 and away without a return the same plans to the bit in all. At 22 / 23, means of three targets: -0.01 to +0.65 K / +0.05 to +0.85 K, money -0.6 to +4.2 % / +0.5 to +11.5 %; without the line -0.03 to -0.01 / -0.09 to +0.02 K. None cooler by 0.05 K.
   Carry: dismissed: confirms the note
2. The fault left below 21 is stated with its figures (8 of 68 cells), and the away and 19.5 nulls are in the tests, named as green before and after.
   Carry: dismissed: done in this head
**Notes for the fixer**
3. The price of 23 °C is NOT told where the person sets it. Only the release note says it; the setting reads "Preferred temperature during waking hours.", `carries.txt` leaves its help text to an unnamed "R13 text group", and the slider comes last. Put one sentence in the help text of `comfort_temp_day` (strings, translations, docs/configuration.md) in commit 2. Give the range, not only the mean: in the designer's own rows 23 °C costs 19 to 21 % for 0.26 to 0.36 K in the three one-zone houses with a full-size pump on the steep cold day, and nothing where the pump runs flat out.
   Carry: R13-SEAM-OBJECTIVE
4. The note ran no day with a peak tariff. There the wish hardly shows: of six houses at 23 °C, only the three zone groups (+0.33 and +0.62 K) rise clearly above what 0.01 K of target moves (up to 0.18 K); none is clearly cooler. So neither text may promise warmer rooms on such days. Five of the six are one or two targets each, so this is a pointer and no measurement.
   Carry: R13-WHAT-IF-DAY-WARMTH
5. #4451's own finding, the sag before the evening at 21 °C, is untouched: at 21 no plan moves. The note's list of open issues leaves it out; the pull request must not close it.
   Carry: #4451
**Commit 4, commit 3, the newest head**
6. Commit 4's corrected figures recomputed from the stored rows: 9 of 34 kinds further off on the cold day, worst 6.03, spring +2.16 (was +1.77), sums 98 to 34 and 205 to 62, the other 12 kinds 36 to 28 and 47 to 56, worst 8.9. All agree. Commit 3's second reader is `stored_at`; its rows (0.20, 0.52, 2.90 kWh) come out the same here, and the named test exists in `_sh_readers`.
   Carry: dismissed: confirms the note
7. Commits 1, 3 and 4 not run on 393ba9020c: no figure depends on it. Run here on ten houses: the plans are the same to the bit in all ten, and the reference's own saving equals the note's to four decimals in all eight that it also has (flat 0.00; wood tank with hot water, cold, -6.03). The full check at both ends stays the fixer's, as the note says.
   Carry: dismissed: confirms the note
