Fix review: merge 5da34abdfbfb26a9a574146ef233ab577648a3d1

pending-ci: gate

Read as its own change over learners-sysid-F's reviewed head 4549481ee7ca, which it contains together with batch B 4623d0edbe48. Head verified on the handoff ref.

## Read and measured

- **The numbers do not move.** My own driver (`ev/parity.py`, output in `ev/parity.txt`) runs the learner on a real coordinator over 400 random intervals, two seeds, on the base and here: mild, sunlit, oversized and NaN ones, missing intervals, counter spans with their own heat, a house scale of 1.17. Answers, ratios, counts, the published parameter, the saves, the reset and the learning view are the same to the last bit, with 109 and 100 folds. Two floors without the lower thermometer, one zone, and one zone with a stray thermometer learn nothing on either tree.
- **The gates kept their order and their edges.** The freeze is asked before the sun, the 6 K and the 1 K gates, and with the same sensors. A NaN difference passes the 6 K gate as before and is stopped at the residual.
- **The two differences the body names** are right and out of reach: `ThermalState` holds a number for the lower floor always, and a ratio that is not a number no longer raises the count.
- **The stored keys and the published keys are unchanged**, so an existing store reads back as it did.
- **Tests.** `tests/features.py` has 5906 checks on both trees; its lines change only in how they reach the learner. The new section's reference ratios were read before the move.
- `tests/closure.py no-copies` and `tests/structure.py` pass at this head.

## Notes

- Finding: three audit harnesses still use the removed names: `dev/audit/harnesses/cop_dither_fabric.py`, `learner_inputs_swap.py` and `r10_heat_meter.py`. `tests/harness_headers.py` reads only what their headers declare, so no gate check runs them on these names. Carry: R12-NZONE-LEARNER
- Note: `tests/entities.py` changes with this group, and the body does not say it was run at this head. It is among the suites the cloud run owes. Carry: dismissed: owed by the cloud test, see `pending-ci`
- Note: not run by me: the whole suites, the mutation sites, the architecture score and the gate. Carry: dismissed: owed by the cloud test, see `pending-ci`
