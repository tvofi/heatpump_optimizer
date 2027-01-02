# State, R13-SEAM-LEARN-EVIDENCE

Code: `handoff-wip/r13-learn-evidence` at f2cbbdd472 (two commits on `handoff-wip/r13-learner-laws-wip` d998f31dc4, coordinator.py alone in the last); the same tree with its history on `handoff-wip/r13-learn-evidence-wip`. Edit on the wip twin, then rebuild the two commits from its tree: the first is the tree with the base's coordinator.py, the second the tree itself.

## Done

- All production parts, docs, 45 checks at the end of tests/features_model.py, the harness dev/audit/harnesses/r13_learn_evidence.py, structure re-recorded lower. The design review's three carries are built.
- Live review L1 to L12 and the second reader's charge-between-two-reads finding answered, each with a check that fails without it. Run again on both trees with the reviewer's own probes: twowords, drops (every drop pattern equals the base), pairlost (1.000 after a replaced meter, 0.997 four days on). needless.py was not on the probe branch when looked for; the table `_LE_INSTALLS` holds its cases.
- The predecessor's two later states (59395ad308, 44c950a210) are merged; where its new drift gates and `passed` meet, a passing state still leaves the promises standing.

## Choices to judge

- A settled loss moves at most 0.3 of its value an hour, not the design's 0.2. At 0.2 the boost replay's settled level stood at 1.0615, over its bound of 1.048 +- 0.01; at 0.3 the replay passes. The finder's open window of x1.75 moves the loss by +0.049 (0.2: +0.032; base: +0.172; null +0.0003).
- A state that came and went between two reads refuses a sample it stood in for over a twentieth. Offline flaps at gaps of up to three hours, other states at up to one; a flapping signal counts by its reads.
- Meters void by replacement only, by what the install reads the heat and the COP from (`fabric_learning._meters_read`); temperature sensors by any change, as before.
- The ratio of a zone settles at 99 % of its way (228 samples), the house at the gains gate (114).

## Measured on 44c950a210, base and head (fc40b6c375, before the last three edits)

- houses: folds equal in all 15 kinds; scales equal but for 0.3733 against 0.3735 in the two houses without a power meter, which are still moving.
- h71 failing checks 9 and 0; h72 admitted 1 and 0; idle_charge misbooked 12.6 and 0 kWh in five days; twin7 6 to 0, 1 to 0, 3 to 0; snapshot days healthy in all arms.
- marks at c2a4a2d010's rule: 60 to 40 folds for a fault, cooling and a stove, 57 for offline, 60 for a defrost; flaps 60 to 53.
- Gate at fc40b6c375: env_drift, closure selftest, validate, edge, backtest, boost_drift_replay, optimality, plan_view, frontend, card.mjs, card_drift ok. features.py failed three checks (a removed or added power meter voided the loss); the cause is L11's and is repaired, the script must be seen green.

## Left, in order

0. Frozen at f2cbbdd472; its gate is running.
1. tests/features.py, tests/features_model.py and tests/entities.py on the head (see "Open runs").
2. The full scoped gate on the head: take the lease, `GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh`, about 55 minutes.
3. `python3 tests/mutation_table.py --scope changed --base origin/handoff-wip/r13-learner-laws-wip --pin-killed`; about 107 added sites. What is not driven is named under "Unpinned sites" in the body.
4. Typing (`tests/typing_ruler.py --mypy`), archscore before and after, the finder's matrix, the head's figures on the final tree; then BODY.md's placeholders (@HEAD@, @PROOF@, @FIGURES@, @CARRY@) and RESULT.md.

## Carries to name in the body

R13-COP-LEARNER: one reading a cycle, the COP slope's default, unconfirmed self-modulating readings. R13-LEARNER-LAWS: unknown gains. R12-SIMPLIFY-P11: the removed code still on main. R13-EMITTER-KNOWN: the valve's false shift, the emitter record's count rule. Two live-bundle figures are unmeasured: their texts are not in the tree.

From the predecessor's own commits: `tests/closure.py no-copies` refuses `_in_band` in tests/features.py (the name of snapshots._in_band, new in 44c950a210), and the comment ratchet counts three sentences over 40 words: draw_range.running_kw, drift.DriftDays.follow and drift.DriftDays.closed_day_error. Typing counts one error more: `_aperture_slope` in fabric_learning.py returns Any (d998f31dc4). The archscore row shared_inplace_writes reads 7 against its record of 3 on the predecessor's own tree (`fold_aperture` writes into the stored moments), which tests/entities.py refuses.

Gate at 9b480a07 (one merge earlier): every script ok up to features_model.py, which was stopped for the merge; entities lacked the census rows of the plant listener, added since.
