Design review: approve b6f41676ae82a0b044dcd4c339415b4a00e4e70b

Part 1 of R12-OWNER-EMITTER-CONDUCTANCE can be built from this note, with the wording of note 1 below: the note's text and its prototype differ there, and only the prototype's rule was measured.

Reviewed: `design.md` and `proto/` at b6f41676ae82a0b044dcd4c339415b4a00e4e70b (revision 5). Base: dc1c212439389e7d4ab7e29e49026b847fb2b64c. Paths are under `custom_components/heatpump_optimizer/` unless they start with `proto/`.

## The half of condition 2

**It is a rule with a reason, not a figure fitted to these rows.**

- **The algebra is right.** With T and O the hourly changes of tank and outlet: sum (O - T)^2 <= sum O^2 gives sum OT >= half of sum T^2, and sum (O - T)^2 <= sum T^2 gives sum OT >= half of sum O^2. Together: sum OT >= half of the larger sum. 200 000 random integer series: no disagreement.
- **It is the note's condition**, `store_limits` in `proto/rows.py` with HALF = 0.5, except when neither has moved. Then the sums of squares say yes (0 <= 0) and the prototype says no (it divides by at least 1e-9). No must win.
- **What it means.** With equal errors, the first half asks which fits the outlet better: "it changed as the tank did" (valve open) or "it did not change" (valve shut). The second half refuses an outlet that moves beside a still tank.
- **The rows would have chosen another figure.** Counted again from `proto/no_store.jsonl` and `proto/rows.jsonl`, by the most the outlet followed while held:

  | Limit | Harmful rows let in, of 17 | Better rows held back, of 34 |
  |---|---|---|
  | 0.3 | 1 | 27 |
  | 0.33 | 0 | 29 |
  | 0.4 | 0 | 30 |
  | 0.5 | 0 | 34 |

  The highest harmful row is `one_rad_mid_trv17` at 0.32, the next is at 0.15. A fitted figure would be about 0.33. The half costs five more rows (`measured_trv20`, `measured_night_trv21_all`, `measured_trv19_21_all`, `measured_low_curve`, `large_trv21_19_hot_valve`) and leaves a margin of 0.18 over the worst harmful row. This counts whether a row would pass the limit at some time; it is not a closed-loop run at other limits.

**The trade is right for Part 1.** 17 saved and 34 held back are both confirmed. The held-back rows keep today's bits, so nobody loses against today; the 17 would pay 5 to 82 more and their time under the minimum would not change by more than 0.04 Kh. Most of the lost warmth is in houses whose water stands or whose outlet is read late, and the note names what can tell them apart later. Lowering the half to win `measured_trv20` would be the fitting this review was asked to look for.

## The earlier findings (verdict 049739bf on 5e493c48)

| Finding | State |
|---|---|
| Revise point: one cold floor vouches for the other's shut thermostats | **Resolved.** The verdict's rows are in the matrix and keep today's bits |
| Decision: the floor over 23 °C | **Quoted**, section 8, point 5 |
| Decision: a thermometer 0.5 K low | **Quoted**, section 11; in `proto/bias.jsonl` only `large_trv20_flow_write` moves, and it improves |
| Note: the measured house stays cold | Explained: the probe's valve curve |
| Note: the pump's set-point (3.4) | **The earlier verdict was wrong**; see note 3 |
| Notes: quick setup's default answers, `coverage.py`, the moved seam | Taken as the fixer's tasks in section 11 |

## What was checked

- From the committed rows: 144 rows, 39 move, none worse; no single start is worse than its own today by more than the noise; no start has a floor longer under the minimum.
- The maximum rule: only `measured_trv21_hot_curve` (under plus over 87.8 to 31.6 Kh) and `measured_hot_valve` (81.1 to 28.6 Kh) go over where today does not. Both pass by far more than the noise.
- 28 runs of `proto/rows.py` (14 rows, starts 0 and 0.2): equal to the committed ones on every key.
- The separability gate (section 9): Part 1 has one number for the house and asks no ratio, so it opens that gate for nobody. The judge's measurement it cites was not opened.
- Siblings: the tip of R12-OWNER-CIRCULATION-PLANNING is still 07e77e49. On main none of the names `emitter_evidence`, `emitter_circuits`, `evidence_stay` or `valve_sample_owner` exists yet. No other place was found that derives an emitter figure from the nameplate outside the owner's readers.

## Decisions named, already ruled

The maximum as a comfort limit and the thermometer as a fault of a reading are quoted in the note as decided "by the orchestrator in the owner's place, 2026-12-25". I have not seen a ruling by tvofi on either. The rule on the maximum has no upper bound on how far over a floor may go; the largest here is 23.72 °C. decision: owner, to confirm with the review of the pull request. It does not hold up the build.
Carry: R12-OWNER-EMITTER-CONDUCTANCE

## Notes for the fixer (binding, not revise points)

- **1. "Over the last day" must read "over the hours of the last day in which a floor was cold".** The prototype stores a sample only after condition 1 has passed. The note does not say so, and the difference decides houses. The same prototype with every hour stored, two starts each:

  | Row | Today | As measured, cold hours only | Every hour of the day |
  |---|---|---|---|
  | `middling` | 2571.6, 2570.7 | 406.6, 367.7 | today's number, never moves |
  | `floor_rad_weak` | 985.7, 909.3 | 583.5, 609.5 | today's number, never moves |
  | `measured_min19` | 7668.7, 7529.5 | 2085.8, 2098.6 | today's number, 2170.0 |
  | `weak_above_strong_below` | 27389.1, 27145.4 | 18631.2, today's number | today's number |
  | `strong_above_weak_below_trv21_all` | 1451.7, 1395.2 | 1235.0, today's number | today's number |

  No row tried got worse than today with every hour, but the cure is lost in cold houses that are warm part of the day. Cold hours are also the right ones: a valve that throttles in a warm hour holds nothing back. Test: a day of warm, throttled hours before cold hours in which the outlet follows must move; it fails if warm hours are stored.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- **2. Write the condition as its reason, and test both forms.** Wording for 3.1: "Over the cold hours of the last day, 'the outlet changed as the tank did' misses by no more, in sum of squares, than 'the outlet did not change' and than 'the tank did not change'. Multiplied out: the sum of the products of the two hourly changes is at least half of the larger sum of squares. Where neither moved, the condition does not hold." In the table of constants the half becomes "follows from this comparison". Test: both forms agree on random series, on equality exactly, and both refuse a series without movement or without a pair.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- **3. Section 3.4 and task 1 of section 11 state something untrue: the learned bias IS added to the written fallback.** The coordinator publishes `flow_bias.bias_k` as `flow_curve_bias` (`coordinator.py:4427`, `:6759`, `:2908`), and `curve_flow_temp` returns the curve plus it (`thermal_model.py:3296`), which `_flow_target` in `pump_arbiter.py` reads. Run on the base: a bias of 3 K raises the result by exactly 3 K at -20, -5 and +10 °C. The note took the sentence from the earlier verdict, which was wrong. The treatment stands: both sides stay on the `today` end point, and the learner still observes the curve without its bias. Correct the sentence, keep the bias in the written value, and run 3.4's test with a bias other than 0; with 0 it would pass although the bias had been dropped.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- **4. After a restart, or a warm spell longer than a day, one hour can decide.** The count of windows is stored and may already be three, while the last day's readings start empty. After the first new window there is one pair of hourly changes, or two, and one hour in which tank and outlet moved alike meets condition 2. Read in `proto/rows.py`, not run; no row restarts. Ask for at least three hours of pairs, as the windows are three, before a rise; run `rows.py` again with it, and test: restored count 3, one following hour, no move, reason `collecting`.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- **5. Zone groups need a stay by name.** The matrix says "Same until the learner takes the owner", but 3.5 has no row for them and 3.1's table says that both conditions hold for any number of zones. On main the group code already multiplies `valve_ua(p)` by `zones.emitter_share` (`valve_store.py:383`, `:1259`), so a moving position would reach those houses unmeasured. `evidence_stay` returns `zone_groups` where `nzone_active`. Test: position 1 fed to a group house gives today's bits.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- **6. Condition 1 reads the entry's `min_temperature`.** `opt_config.min_temp` starts as that value, but `away.py` lowers it for economy and absence, and `unwidened_min_temp` is set only when it is widened. Test: with the band widened, a floor at 19.5 °C under a minimum of 20 is still cold.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- **7. "Followed by 0.50 to 1.00" in 3.1 leaves out the rows whose valve the plan writes.** They moved at -0.08 to 0.03, since condition 2 is not asked there. Say so beside the figure.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE

Not checked: any product test suite; a closed loop at limits other than the half; starts at 0.4 K in the runs above; whether the real house's outlet follows its tank, which the local seat checks first (section 8, *The real house*); the prototypes of Parts 2 to 4, and those parts beyond their dependence on Part 1; file count and churn, which the note does not state. Sections 5 to 11 were read through an extract, sections 8 and 9 verbatim. No token count is reported by the harness. The changed copy of `rows.py` is described in note 1 and not attached.
