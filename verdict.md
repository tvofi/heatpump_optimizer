Fix review: merge edd89737487f2518dc072aa64bad70a599e41f1a

bus-nonce: e0e2e113adf57ea6934b967fdf4579de
pending-ci: gate

## Findings

- Follow-up: the owner's relayed ruling reads "the smallest width passing the per-scenario check, design recommendation tau = 0.002 kW". Measured across four kernels, the two halves disagree: no width up to 0.016 passes the 1.25x per-scenario check on all four. The head keeps the design's 0.002 kW and drops the per-scenario criterion. The body records this as `pending owner confirmation`. The width is the approved design's, so it is no departure under step 15. Which half governs is the owner's call, made by the approving review this PR needs anyway. Carry: dismissed: the owner decides it in the approving review on this PR, and the body already surfaces it as pending owner confirmation

## Evidence

Round: second (delta over the reviewed head 0cf41d94b0797c67e2c1578f906a480f815c8b1d).
RESULT previous block resolved: (g2) no longer compares committed to uncommitted against a bound fitted on one kernel. It runs the softplus descent and the hard hinge (`optimizer.DESCENT_HINGE_KW = None`) on the same scenario in one process and bounds softplus <= 0.9x hard. `optimizer.py:4256,4259` read `DESCENT_HINGE_KW` from the module global at call time, so the patch reaches the descent.
RESULT kernels (ev/kernels_g2.txt, ev/g2_probe.py; `cloud-setup.sh --kernels`, head tree), hard / softplus at 0.002: SkylakeX 3704/2120 = 0.572; Haswell 3172/1992 = 0.628; Sandybridge 2976/2248 = 0.755; Nehalem 3462/2070 = 0.598. All four pass the 0.9 bound. The hard counts equal the body's base column (3704, 3172, 2976, 3462). Every figure in the body's 0.002 row and in its 0.572 to 0.755 range re-derives exactly.
RESULT width claims: at 0.0005, Haswell reads 0.917 and Sandybridge 1.096, both over 0.9, matching the body's "1.10x on one" and its 2908/3172 and 3262/2976. At 0.001 and 0.004 all four kernels read at or under 0.9 (max 0.775), matching "every width from 0.001 up" for the widths probed. features_plan's "at most 0.76x" holds (max 0.755).
RESULT mutant (ev/mutant_batch_operand.txt): in a `git archive` copy, optimizer.py:4259 with `DESCENT_HINGE_KW if descent else None` set to `None` reads hard=3172 soft=3172, ratio 1.000, and (g2) fails. The test detects the fix's removal. The previous round's six mutants stand, because the production code is unchanged in the delta.
RESULT features_plan at head (ev/features_plan_head.log): ALL 102 FEATURE CHECKS (PLAN SEAM) PASSED. The new threshold_excess bound check and the mutation-ledger entries (CONST, CLAMP_DROP, GUARD_OFF, RETURN_DEL on threshold_excess) cover the delta's new pins.
RESULT scope: the production delta is one comment in tariff.py (lines 766-769), so nothing widens (step 12). The previous verdict's Residual about structure figures was dismissed and stays so.
RESULT merge-tree: `git merge-tree --write-tree origin/main edd89737487f2518dc072aa64bad70a599e41f1a` exit 0, no conflict. The roles diff from the merge base to main is empty.
RESULT version: the delta touches no VERSION, manifest, RELEASE_NOTES or claim file.
RESULT harness: the probe is this reviewer's (ev/g2_probe.py). It runs stress.py's own build_case and sweep_combinations. No finder's harness is named. stress (g2) is the finder's instrument.
RESULT CI: `merge_train.py classify edd89737487f2518dc072aa64bad70a599e41f1a --pr 4070` read WAIT from 02:25 to 02:54 UTC, polled every ~90 s (ev/classify.log; last: "WAIT edd89737487f2518dc072aa64bad70a599e41f1a pending: gate red: none"). The relay posts once the head is green.
