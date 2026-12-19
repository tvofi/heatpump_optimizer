STATUS: FINAL

# R12 pre-intake judge, D2 (mathematical and physical sanity)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Judge environment: 4 cores, load1 0.2-1.2, thread_factor 0.998-1.000 on every judge run (one product-floor run read 2.58 under a parallel job; its metric is a count).

- Findings in: 25 (k1: 4, k2: 6, k3: 15). Verifier votes: 75 confirm (L1 25, L2 25, L3 25), 0 refute, 0 void.
- Rulings: 25 real, 0 duplicate, 0 void. Verdicts: 14 verified, 11 weakened (severity).
- Cross-dimension dedup against the judged issues of D1, D4, D5, D6, D8, D9, D10, D11, D12, D13, D14, D15, D16, D17: no duplicate. Related but distinct (different seam or covariate; neither perturbation moves the other's harness), named in the bodies: D2-k1-1 vs D12 "Unseen DHW charge on a counter-metered pump is booked as space heat"; D2-k3-10 vs D14 "Sysid adoption gate does not price a told COP or outdoor reading error"; D2-k2-5 vs D16 "Both step's hot-water leg decided by float noise and a leg measured from now"; D2-k2-4 vs D16 "Flow set-point feedback loop delivers well above the booked space kW".
- Security or privacy dropped: 0.
- Issues to file: 25 (high 2, medium 9, low 14). No two survivors share one owning seam and one fix; leg-level pairs (D2-k2-4 command / D2-k2-6 booking), settlement pairs (D2-k3-4 / D2-k3-5; D2-k3-6 / D2-k3-8) and internal-gains pairs (D2-k3-11 / D2-k3-12) each need fixes in different places.

## Judge measurements (re-runs at the baseline, detached worktree)
- D2-k2-1: baseline 56/288 (min delivered COP 0.873591). The finder's perturbation A disables the derate (equals the null); judge's discriminating product-floor perturbation (dhw_charge_kw floored at the draw, derated_cops floored at 1.0) -> 0/0/0. Not void.
- D2-k2-3: valve.same 44696 -> 6018 under tankcop; direct null unchanged. Reproduced.
- D2-k3-5: gap -2.3808 kWh_th -> 0.0000 under publish_buffer. Reproduced.
- D2-k3-8: ratio [-0.3, 4.5] 8/8 -> [1, 1] 0/8. Reproduced.
- D2-k3-11: day-90 -0.547 kW / -9.13%; null +0.004 / -0.17%; perturb -0.691 / -10.88%. Reproduced; mechanism restated (gate ordering is not the lever, per L2's gate-open control; the scale bias exists with learning off from the fixed 0.3 kW internal gain).
- D2-k3-14: seams (a),(b) do not move under the stated perturbation; judge perturbation (floor_in_force_kw at the true 1.5 kW floor) refuses both, seam (c) moves under the stated one. Not void.
- D2-k3-15: samples 0 -> 500 under --perturb-basis. Reproduced.

## Scope narrowed on two findings
- D2-k1-3: seam (b) dropped (occurs with zero draw and combi off, L2); seam (a) stands.
- D2-k3-12: quantised-noise cell dropped (bias rises without the clip, L1); white-noise clip asymmetry stands (L2 symmetric-clip control removes it).

## Carry
- Carry: D2-k1-1's fix is judged against both buckets (sub-threshold leak and the detected-charge space drop).
- Carry: D2-k1-3 seam (b), a two-zone valved buffer settling below every neighbour at zero draw (9.91 C), is an unmeasured M1 lead for the next round.
