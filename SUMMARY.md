STATUS: FINAL
# D2 verifier, lens 1 of 3 (V1 reproduce: contract steps 1, 3 and the perturbation)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktrees, one per sub-seat. Input: refs r12pre/find/D2-k1 (4), -k2 (6), -k3 (15) = 25 findings, all examined.
Verdicts: confirm 25. Security/privacy findings dropped: 0.

Method: each finding's harness re-run as its header states (threads pinned to 1, thread_factor 1.000 on every reported run, load1 0.8-7.3 on a shared 4-core box). Every metric is a count, energy, money, temperature or ratio, so none is contention-sensitive. Each perturbation was applied and re-run; production edits were reverted. Each stated null control was run. Step-3 attacks are recorded per finding in verdicts.jsonl `attacks`. Deviation: D2-k3-4 ran at --jobs 2 on a reduced cell set that includes its demonstrated cells.

| id | verdict | severity note (lens-1 sub-seat) |
|---|---|---|
| D2-k1-1 | confirm | low fits: leak at most 0.087 K slab over a 30-90 min interval. Note that the proposed energy-threshold fix, like the perturbation, sends the detected runs into the space-dropped refusal (-1.2..-1.3 K at the same points), which is a larger error in the opposite sign; a fix should be judged against both buckets. |
| D2-k1-2 | confirm | medium is at the upper edge: the default wood tank is 500 L (const.py:367), where the null holds; the effect needs a wood tank near the 50 L minimum and a demand concentrated into a 30-60 min window (0.455 K at 500 L/day, 2.73 K at 1000 L/day). |
| D2-k1-3 | confirm | low agreed: at realistic draws (2-10 kW) the undershoot is <=0.12 K and appears only in the two-zone store starting 2 K above inlet; the large margins need 30-120 kW step-mean draws. |
| D2-k1-4 | confirm | low agreed: only shown on a forced constant-p_max replay; no solved plan was shown approaching the 55 C ceiling. |
| D2-k2-1 | confirm | Opt-in (default derate 0) and confined to cold outdoor with 55-65 C tanks at max power; medium is the upper end of what this earns. |
| D2-k2-2 | confirm | Low is right: it needs a user input error, and the effect is mispricing rather than an unsafe actuator write. |
| D2-k2-3 | confirm | capacity_curve_enabled defaults to False, so this binds only an opted-in install (seam (a) further needs a throttled mixing valve); the comfort consequence when it binds is real (room min 16.03 vs 16.68 C at UA 0.3). High is arguable; medium-high on reach. |
| D2-k2-4 | confirm | Default config produces 1-9 both steps per day, in shoulder only; the per-step ratio is large but the daily energy at stake is small (0.13-0.73 kWh in the harness). Medium is at the upper end. |
| D2-k2-5 | confirm | 0.6-1.2 kWh per five climate-days at default config; low-medium on magnitude. |
| D2-k2-6 | confirm | Low is right: opt-in, demonstrated at a derate double the documented typical maximum, and coupled to D2-k2-4's leg-level mismatch. |
| D2-k3-1 | confirm | The percentage magnitudes come from a strong synthetic approach (full p_max for three 5-min bins per run entry); with a learned approach the size will differ. The inconsistency between paths is structural, but 'high' rests on magnitudes not measured with a learned approach. |
| D2-k3-2 | confirm | Flat-price slab cold ratios (0.855, 0.898) show some of the slab shortfall is present without the 25th-percentile price, so the share due to the refill quantile is smaller than 0.69 vs 1.0 suggests for the slab. |
| D2-k3-3 | confirm | The discontinuity is real, but only the first L-BFGS-B run's converged point lands on it; the final run's point carries none (maxJ 1.9e-10), so a plan-cost or plan-shape consequence is not demonstrated. Medium may be generous without that. |
| D2-k3-4 | confirm | The miss is bounded by the buffer's drawable heat (about 18 kWh_th, 5.2 SEK at varying prices, 0.72% of the month's saving) and arises once per drawdown from an above-curve start; ordinary months show 0.16..0.25 SEK. Medium looks inflated; low fits the measured consequence. |
| D2-k3-5 | confirm | Consequence is a savings-ledger understatement of about 1.4 SEK/day (about 40 SEK/month) on unvalved two-zone installs with a modelled buffer and no buffer probe; no control action is affected by this harness's evidence. 'high' rests on the ledger error alone. |
| D2-k3-6 | confirm | The signed mean depends on phase (+0.00633 at phase 7, -0.00572 at phase 0), so the claimed mean bias is not systematic over real unaligned phases. Read the magnitude as per-interval error of up to about 3.5%. Medium is still fair for the deterministic month misbooking of ledger lines. |
| D2-k3-7 | confirm | The code states this over-charge as an intentional conservative bound. The stated reason, that the plan runs past midnight and tomorrow has no maximum, does not cover windows dated today, which already carry window_days. So it is a real mis-pricing, but it is documented: it makes the plan more peak-shy rather than causing an under-charge. Medium is arguably high; low-medium fits a documented conse |
| D2-k3-8 | confirm | The headline ratio (up to 4.5, or -0.3) overstates the impact. The money gap per surplus-covered kWh is import minus export. The fix also needs a measured-surplus source that the settlement does not have today. |
| D2-k3-9 | confirm | Low is right. The week-level bias is +0.125 SEK per constant kW, and the behaviour needs a user-entered window edge off the quarter grid. |
| D2-k3-10 | confirm | The confidence claim (0.29-0.30, indistinguishable from unbiased) is not printed by the harness and was not verified. The harness's own worst_weighted_scale_err (blend weight x bias, what the learner receives) is 0.82-3.35% across drift levels, so the delivered scale error is a few percent; medium is at the upper edge. |
| D2-k3-11 | confirm | The learned profile essentially stays at the 0.3 kW prior (gains_err about -0.5 of a 0.8 true gain) rather than walking far away; the 'drifts away' part is small (-0.508 -> -0.547). |
| D2-k3-12 | confirm | The quantised_0.1C cell (the largest number, +0.436 kW / +6.84 pct) is mis-attributed: removing the clip raises it to +0.557 kW. The stated fix (noise-attenuated hourly mean) is untested against a deterministic rounding bias; a fixer should treat the quantised cell as a separate mechanism. |
| D2-k3-13 | confirm | The failing cells need a charge that starts after its 15-min slot ended and a 5-10 min cadence; the three-combi-type replication adds no independent evidence (identical capacity). Medium is at the upper edge for a learner bias confined to that corner. |
| D2-k3-14 | confirm | Seam (a) is limited to a record whose first samples are experiments (before any ordinary run sets config); seams (b) and (c) are the broader ones. |
| D2-k3-15 | confirm | The --perturb-basis arm is a harness-side substitution, so it shows the consequence chain more than an independent mechanism; the production evidence is the cop_estimated=True / earned_basis=measured_heat contradiction in the baseline row. |

## Method notes the judge should weigh
- D2-k3-12: quantised-noise cell (+0.436 kW) is not caused by the clip. A probe with the clip removed gives +0.557 kW, and on white noise the bias vanishes without the clip (-0.066 kW). The clip mechanism holds for white noise only. Probe: verifier scratch (noclip.py), not committed.
- D2-k3-14: the stated perturbation moves seam (c) only. Seams (a) and (b) were moved by an added temporary edit (draw_range.py:949 floor read with no config: 1.50 -> 6.00 kW) and by a wider agreement tolerance (0.55: cfg_low 0.300 -> refused).
- D2-k1-1: the 0.25 K perturbation moves runs into the detected-charge bucket (space_dropped_on_detect up to -1.30 K). A fix is judged against both buckets.
- D2-k1-3 and D2-k2-1: the perturbation imposes the tested floor or disables the derate, so it equals the null arm. Movement is near-built-in.
- D2-k1-4: the swept maximum is 92.786 C (summer_dhw_only, negative_prices), not the 78.3 C stated. Evidence comes from a constant-p_max replay, not a solved plan.
- D2-k3-15: the basis perturbation substitutes the flag inside the harness. The evidence is the baseline contradiction (cop_estimated=True earns measured_heat).
- D2-k3-3: the jump sits at the first L-BFGS-B run's point only. The last run reads maxJ 1.9e-10.
- D2-k3-13: the three tank types share capacity, so 8/30 is one result repeated three times.
