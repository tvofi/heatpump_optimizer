# Round 12: findings without a register row

Five of the 248 round-12 findings on origin are real and had no register row. All five are from D14. One is medium, four are low.

Judged at main b669484abf and at the finders' baseline 3b7bae2f, with `harness/judge_unregistered.py`; load1 under 2 throughout. The numbers of D14-s3-93, D14-s2-07 and D14-s3-04 are the same at both. For D14-s2-05 my harness cannot load the baseline's older ratchet; the finder's gives 3 at both. For D14-s2-06 the pull request is skipped at both, but the null control is RUN at main only: the baseline skipped every pull request.

| row | finder id | verdict | severity | class | carry |
|---|---|---|---|---|---|
| D14-s3-93 | D14-s3-03 | weakened | medium | N-silent-zero | R12-MOVE-M1-INPUT-BOUNDARY |
| D14-s2-07 | D14-s2-07 | weakened | low | P1 | R12-SEAM-learners-sysid-F |
| D14-s3-04 | D14-s3-04 | weakened | low | N-order-coupling | R12-SEAM-learners-admission-F |
| D14-s2-05 | D14-s2-05 | weakened | low | I3 | R12-GOV-selftest-seat |
| D14-s2-06 | D14-s2-06 | verified | low | I5 | R12-GOV-scan-coverage |

## D14-s3-93: One cycle with no pump-heat reading sets the wood tank's pump-origin energy to 0

- Place: external_heat.py:account_provenance (line 297)
- Number: 8.99 kWh -> 0 kWh, fire share 0 -> 1, free heat 0 -> 2.40 kW in one cycle; 6.53 kWh of excess free heat over 6 h, 315 min until the energy agrees again with the pump at 0.4 kW
- Perturbation: hold the energy and share while the heat is unknown: 0 kWh lost, 0 kWh excess
- Null control: no gap: 0 kWh; separate tanks: 0 kWh
- Judgement: `wood_coupling_kw` answers None both for "this plant has no coupling" and for "the pump's heat or a temperature is unknown". The caller books 0 for both. The heat is unknown whenever neither a heat meter nor the power sensor reads. Weakened from high: "permanently" is wrong, the energy builds up again while the pump charges, and `free_heat_kw` only moves while the detector is active or fading (my harness holds it active).
- For the fix: Tell "no coupling" from "unknown". On unknown keep the energy, debited with the tank's own, and the share. Null control to keep: separate tanks stay at share 1. A gap of the buffer sensor takes the same branch; a gap of the pump-tank or wood sensors takes it through `e is None`.
Carry: R12-MOVE-M1-INPUT-BOUNDARY

## D14-s2-07: One charging sample above 75 K empties the learned charging offset at the next restart

- Place: flow_lift.py:ChargeOffset.observe (line 179) against ChargeOffset.restore (line 198) and store.py:_CHARGE_SAMPLE
- Number: 21 samples held, 0 restored; offset 15 K -> the 10 K prior. Same for the space and the hot-water window
- Perturbation: bound the sample at observe: 0 lost
- Null control: 60 over 45 degC: 0 lost
- Judgement: Weakened from medium. Only 10 of 187 supply/store pairs on a 5 K grid exceed 75 K, and all need both a supply of 85 degC or more and a store of 20 degC or less, so it takes a sensor fault or a very hot outlet. The learner falls back to its prior and needs 5 samples. The negative half of the brief's claim does not hold in production: `fold_charge`, the only caller, drops a supply not above the store (0 of 21 lost). Only a direct call of `observe` stores a negative.
- For the fix: Apply the restore bound [0, FLOW_SUPPLY_MAX_C] in `observe`, which closes the negative too. One domain, both ends.
Carry: R12-SEAM-learners-sysid-F

## D14-s3-04: A cycle without a pending prediction makes the next coupling sample span two intervals

- Place: coordinator.py:_record_accuracy -> _fold_flow_lift -> FlowCurveBias.advance_coupling
- Number: one gap in 24 cycles: 1 of 22 samples wrong, learned share 0.152 against 0.166; four gaps: 4 of 19 wrong, 0.164 against 0.193
- Perturbation: advance the anchor on every cycle: 0 wrong
- Null control: a steady wood-tank rise: worst error 0.003
- Judgement: `advance_coupling` says "every closing interval, whatever the gates", but its call sits inside the pending-split gate. Weakened from medium: the 4.0x figure is one sample of a hand-built sawtooth, and the learner takes a median, so the share moves 9 to 15 % there. D7-s2-03 (same function, same group) is another defect: which intervals may teach.
- For the fix: Advance the anchor before the pending gate in `_record_accuracy`, as `_defrost_window.close(now)` does.
Carry: R12-SEAM-learners-admission-F

## D14-s2-05: The controls of three ratcheted classes run nowhere

- Place: dev/audit/config/class_ratchet.json gate_self_test=false for N-finally-return, N-leaf-imports-solver and P2
- Number: 3 classes whose null control and perturbation the gate skips; 0 callers pass --self-test in .github, tests/*.sh, tools/ci, tools/pr or .githooks
- Perturbation: gate_self_test true for all: 0
- Null control: class_ratchet.py run with --self-test: 0
- Judgement: Weakened from medium: the counts themselves are still held on every gate run; what is lost is the proof that a detector still sees its class. Run by hand at 39655b09, side by side: N-finally-return rc 0 in 57 s, N-leaf-imports-solver rc 0 in 31 s, P2 rc 0 in 685 s.
- For the fix: Run `class_ratchet.py --self-test` for the three on a lane that can pay for it (nightly).
Carry: R12-GOV-selftest-seat

## D14-s2-06: bugclasses.json says the work-drift check runs on every pull request that reaches the solve; it is skipped there

- Place: dev/audit/config/bugclasses.json N-solve-recompute barrier text against tests/run.sh:lane_stress
- Number: 1 sentence; the guard answers SKIPPED for a pull request that changes optimizer.py
- Perturbation: the same diff on a push: RUN
- Null control: a pull request touching tests/stress.py: RUN
- Judgement: The finder's own harness no longer runs at main, because the guard was rewritten; mine drives the current one. Class: I5, not the class whose text it is.
- For the fix: Correct the sentence: main and full gates, or a pull request that touches the stress files.
Carry: R12-GOV-scan-coverage

## Small carries

The controls of N-finally-return, N-leaf-imports-solver and P2 (gate_self_test false at class_ratchet.json 75, 128 and 1569 at 39655b09; 75, 128 and 1811 at b669484a) are run by nothing. The group's `files` need dev/audit/config/class_ratchet.json and the workflow that runs them.
Carry: R12-GOV-selftest-seat

i2_scope_divergence.py:54, n_silent_zero.py:212 and p2_fact_twice.py:72 skip an unparsable file with no message. Each read 0 files, raised nothing and wrote 0 bytes; the same file made parsable: 1. The count then falls, and the ratchet reads a fall as a pass. Fail on it, with a refusal control for each. The group's `files` need the three scripts.
Carry: R12-GOV-scan-coverage

## The other D14 findings

The register gives these ids to other findings. Matched by title and place:

- D14-s1-01 is register row D14-s1-02.
- D14-s1-03 is register row D14-s1-04.
- D14-s1-04 is register row D14-s1-05.
- D14-s3-02 is register row D14-s3-03.
- D14-s2-01 is a duplicate of D3-s3-01 (R12-SEAM-test-gates-F): both are the byte offset in GUARD_OFF. At main no line triggers it today (1 -> 0), but the slice is still there.
- D14-s2-02: fixed at main, finder's harness 2 -> 0. No row.
- D14-s2-03: fixed at main, finder's harness 3 -> 0. No row.
- D14-s2-04: fixed at main, judge's harness 1 -> 0 (the finder's no longer runs at main). No row.
- D14-s1-02: refuted, the raw text reaches no message: 0 at baseline and main, 1 under the perturbation; 0 of 34 service raises lack a translation key.
Carry: dismissed: refuted by the judge's number
- D14-s3-01: refuted, one model step, 0.06 ms per cycle on the loop; 96 steps in the same place take 5.0 ms; the class needs work that starves the loop.
Carry: dismissed: refuted by the judge's number

## The other seats

- D5, D6, D11, D13 and D2: every id with a row or a duplicate ruling is used for one finding only. 187 texts were matched to the register's; the other 46 carry a judge's ruling under their own id, except the five below.
- D5-s4-19 (void), D5-s5-04 and D5-s5-10 (fixed at main) were ruled on by the late D5 judge. Not gaps.
- D6-s7-03 and D6-s7-09: the verifier refuted both and no judge had ruled. Ruled here:
- D6-s7-03: refuted, without API data enumerateMerges answers mode "subject" and reads the suffix, which is the trap the sentence warns of.
Carry: dismissed: refuted by the judge's number
- D6-s7-09: refuted, adoption_decision gates on the half-width of the fit's heat-loss interval, which is a confidence gate.
Carry: dismissed: refuted by the judge's number
- D15: three finder refs, 0 findings.
- D3: no finder ref is on origin, so its reports could not be compared.

## What is not settled

- Five register rows have no text on origin: D14-s1-01, D14-s1-03, D14-s2-01, D14-s2-02 and D14-s2-03; D14-s2-04 is a sixth, marked baseline-only. So I cannot rule out that one of them is a finding above. The nearest is D14-s2-02, which shares class I3 with D14-s2-05. Its group R12-INSTR-CLASS-BARRIERS is done, and the defect is still at main.
- R12-MOVE-M1-INPUT-BOUNDARY gets D14-s3-93 because it is the only open behaviour group whose files include external_heat.py, and it already holds D1-s2-10 in that file. No learner group lists the file.
