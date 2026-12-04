Fix review: merge 280cac23178be50a0f821eda6e53bf35ac46f611

bus-nonce: ebc5998dcc39ec4578ccfb2408c3df21

Round 1 (first review; full scope). Head re-read at 280cac23178be50a0f821eda6e53bf35ac46f611.

## Findings

- Follow-up: the bound's configured-ceiling read is unpinned. Replacing `configured_flow_heat_c(replay.get("entry", {}).get("options", {}))` in `line()` with `55.0` (R1), or with `configured_flow_heat_c(replay)` (R4, wrong level, falls back to the default), leaves `--self-test` at rc=0, because no control sets the flow-ceiling option, so every control reads the default 55 °C. The read mirrors `steps()`'s own `configured_flow_heat_c(opts)` on the same `entry.options`, so the code is right at this head. Only a regression is undetected, and only on a download from a non-default-ceiling install. Control: a synthetic control with a non-default ceiling whose expected `bound_kw` differs from 0.45 must kill R1 and R4. Carry: #3106

## Evidence

- RESULT classify: `GREEN 280cac23178be50a0f821eda6e53bf35ac46f611 pending: none red: none` (ev/classify.txt). `tests / nightly-status` reads failure in the packet digest. It is not in `merge_train.py owed-reds`, so it is owed no answer and blocks nothing.
- RESULT merge: `git merge-tree --write-tree origin/main 280cac2317` rc=0, so it merges cleanly.
- RESULT head: cc7182aafa is an ancestor of 280cac2317. `review_carry.py cc7182aafa 280cac2317` prints CARRY: the commits after it are a main merge and the delivery row. I ran every measurement below at 280cac2317 itself.
- RESULT self-test at head: five `ok` lines, rc=0. `--synthetic` reproduces every figure line in the body, including `bound_kw=0.45 verdict=linear` and `synthetic-bowed ... max_resid_kw=0.75 bound_kw=0.1875 verdict=non-linear`. I re-derived both by hand: 0.15×(0.5+0.1×(55−42.5))=0.45, and 0.15×1.25=0.1875 (gain 0, mean 1.25, residual |2.0−1.25|=0.75). `AGREE_TOLERANCE = 0.15` is at draw_range.py:64. The harness sha1 is f0b018988c… at the head and aee09f9832… at the base, matching the body (ev/head_runs.txt).
- RESULT mutants (ev/mutants.txt), each restored after the run: M1 `<` KILLED (3 FAIL), M2 no tolerance KILLED (3), M3 draw at the mean KILLED (2), M4 constant verdict KILLED (1), R3 the flat control dropped KILLED (MISSING). These match the body's counts. M5 `got = want` SURVIVED, which is the body's instrument null. R2 `>=` SURVIVED: an equal-float boundary that no real reading hits, recorded and not a finding. R1 and R4 SURVIVED: see Findings.
- RESULT test-first: the daaeb7e1c3 harness at the old code gives rc=1 with FAIL on synthetic-linear and synthetic-download, as the body states (ev/testfirst_daaeb7e1c3.txt).
- RESULT scope: the diff touches only `dev/audit/harnesses/r10_cop_gate_band.py` and `dev/programme/delivery/4084.md`. It does not touch VERSION, the manifest, RELEASE_NOTES, a claim file, a golden fixture or a budget file, so steps 4, 5, 14 and 16 have nothing to measure. No production line moved, and the `mutation` lane drawing no mutant is expected (`changed_lines`). I cite CI for the gate and structure (`gate`, `tests / closures`, `tests / coverage-ratchet` all success) and did not re-run them.
- RESULT class: there is one seam, the harness's own decision rule. There is no finder's harness to run at both ends beyond this one; I ran it at the base (by sha) and at the head per the body's figures.
- RESULT residual: the body's residual (no in-band evidence; closed on the 2026-12-04 ruling) carries `dismissed:` with its reopening command in the docstring. I checked that the two committed replay fixtures print `fit=none` at the head.
