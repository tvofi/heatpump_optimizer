Fix review: merge 1e6d9668313d879fd46db3d9a060b4330e5cf520
pending-ci: gate

R12-CLASS-CLOSE-PRODUCT part 3, round 2: the delta since 00860f72ce, and the rows for one zone, two zones and three zone groups against main. Main's production code equals the part's base 32ae616ba0 but for the version stamps.

## The round 1 block

Resolved. The delta is one commit that adds three checks to tests/features_model.py; no production line moved. The body's matrix now has a row for zone groups and names a check for each layout.
- With main's fold under the head's tests, 6 of 689 checks fail, the three new ones among them: gaps of -0.3813 (one zone), -0.0299 (two zones) and -0.3813 kW (three groups) against the bound of 0.01.
- At the head features_model (689), entities (3357), structure and class_ratchet pass.

## The rows

My own harness (ev/rows.py, ev/ens.py), not the finder's. The plant is mine: explicit 5-minute steps, air within about 0.02 K of the model over a day in each layout when both hold the same house. The learner is the product's fold and replay, 60 days, 4 seeds, the same readings for both ends. The sun is left out of the plant and hours 9 to 14 are never folded.

Learned gains, mean error over the day in kW, and the mean of the unsampled hours where the truth is 0.2, evening peak, main to head:
- one zone 0.218 to 0.086; unsampled 0.90 (the ceiling) to 0.37
- two zones 0.187 to 0.096; 0.77 to 0.41
- three groups 0.207 to 0.070; 0.90 to 0.36

The learned heat loss is the same at both ends to the printed digit in all 21 rows. In the flat and no-gains rows the gains error moves by 0.003 kW or less, except one zone at 0.8 kW, 0.052 to 0.033.

The owner's one number: bill plus comfort at the product's weights less the end heat, lower is better. The product's solver runs on its shipped 15-minute grid, replanned every 6 h over one day. Each draw has its own weather, prices, start hour and start temperature. The null is main's profile plus 0.001 kW. Head minus main, mean (standard error), 11 to 15 draws a row:

| true house | one zone | two zones | three groups |
|---|---|---|---|
| evening peak | -0.69 (0.23) | -5.0 (4.0) | -0.92 (0.59) |
| evening, loss 1.25 | -4.3 (2.4) | -2.9 (7.4) | +8.5 (4.0), see below |
| evening, loss 0.8 | -0.62 (0.08) | -4.2 (3.6) | -0.92 (0.61) |
| evening, mass 0.7 | -17.0 (8.6) | -24.9 (13.4) | +13.5 (7.2), see below |
| flat 0.3 | +0.08 (0.06) | -1.3 (1.3) | -1.6 (2.0) |
| flat 0.8 | -0.06 (0.04) | +1.2 (1.5) | -0.02 (0.15) |
| none | +0.02 (0.03) | -2.4 (4.0) | -2.3 (3.3) |
| all, head | -3.2 (1.4) | -5.7 (2.5) | +2.4 (1.4) |
| all, null | -0.27 (0.18) | +2.7 (1.6) | +0.05 (0.64) |

The two group rows that read worse were run again on 36 fresh draws, chosen before looking, with the exact true loss and gains as a fourth arm (ev/rep.py):
- loss 1.25: +0.18 (1.34), null +0.29 (0.79). The first reading does not repeat.
- mass 0.7: +1.4 (4.2), null -3.8 (2.7). Inside the noise. The exact true gains read +7.6 (5.2) there, so nearness to the true gains does not lower the score in that row: the configured mass is 30% off, which this fold does not touch.
- In the draws where no arm went under the floor the difference is +0.007 (0.060) and +0.016 (0.071).

No row is worse beyond the noise. What this cannot show: a rise of a few units in the group row at mass 0.7. A handful of steps under the floor carry nearly all the scatter. On a single fixed two-day path that row read +7.8 at each of three seeds; the draws show that this belonged to the path.

## Simplicity

The fold's change takes one mean of the values it holds, for every layout, with no branch, threshold or zone argument. The delta adds no rule or constant.

## Notes

- Note: figure: the bill figures of round 1 (mine) and of the body's zone-group paragraph summed the comfort terms at every 5-minute step, 12 an hour, under a plan solved by the hour. The product sums them once a plan step, 4 an hour as shipped. That is part of why they were too noisy to read. The table above replaces them.
  Carry: dismissed: replaced by this table
- Note: figure: the body's two-zone room errors read unchanged for the daily shape (.164 to .164). In my plant the two-zone gains do move, as listed above. The scripts behind the body's two room-error tables are not in the branch, so I did not re-derive those tables.
  Carry: R12-CLASS-CLOSE-PRODUCT
- Note: solver: with two zones a change of 0.001 kW in the gains moves one day's score by 4 to 27 (sd). The plans run along the comfort floor and settle in different local optima. It is so at both ends and not from this part.
  Carry: R12-CLASS-CLOSE-PRODUCT

## Not run

The gate, the mutation table, env_drift, generality_matrix and stress were not run here. The set-back, disinfection, mode, store, stop and wood-price changes were reviewed in round 1 and have not moved since. Houses with a mixing valve, a buffer store, hot water or cooling were not driven for the gains rows; the fold reads none of these. The red history was not read here.
