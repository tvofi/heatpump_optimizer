Fix review: merge 50b40df29a8b1a6cc75b8641543c63097e6b9095

bus-nonce: 82e1a97d887413cbc5abc2a8e967abdc

## Scope

Round 2 on this PR (one earlier `Fix review:` verdict, blocked at 1b6f9d5d6092474b440ce1f3db08998edbc8b575 class-open). Packet scope: delta. The PR's own delta since that head: 7b0fbe9db6, 6ba6069872, c816449d48 (three checks in `tests/features_inputs.py` pinning the COP learner's `measured_heat` readers), cccaafef18 (`InstallCapability.can_duty_cycle` rewritten as one boolean expression), 68b2c58518 (a check for its `"frequency" in self.writes` operand) and 5be276d073 (two ledger pins); everything else in the 127-file delta is main merges. The one production delta, `thermal_model.py` `can_duty_cycle`, is behaviour-identical (below), so it puts no already-reviewed code at risk and the review is not widened.

## Previous verdict's findings

- Block (class-open, COP learner readers of the widened `measured_heat`): resolved. The body's behaviour-moves paragraph and ## Figures now disposition each reader of `git grep -n "measured_heat\b" -- custom_components` (38 lines at this head, re-counted: ev/measured_heat_grep_count.txt), and each moving reader is pinned. This seat ran every hand mutant the body lists through `tests/features_inputs.py` at the head (ev/hand_mutants.txt); each failure matches the body's A/B/C table check for check: `_fold_measured_cop` False: A, B fail; `_admits` `and True`: A, B; `_judge_ratio` `_admits(..., False)`: A; `release` `_admits(..., False)`: B; `release` `reset(False)`: B; `ScaleProbe.reset` dropping `not measured_heat`: B; `cop_measured` `self.measured_heat` to False: C.
- Paperwork (vacuous_probe rule-C `flow_meter.py:125`, `:216` LINE_REVERT): answered in the body's ## Mutation proof with the killed-by results this seat measured in the previous round.
- Finding (P2 inherits the `measured_heat` changed set): carried in the body as Carry 2 to R11-OWNER-FLOW-METER-HEAT-P2; this verdict leaves it there.

## Evidence

- RESULT head: PR API reads head 50b40df29a8b1a6cc75b8641543c63097e6b9095, state open, mergeable_state clean (ev/HEAD.txt).
- RESULT ci: `merge_train.py classify 50b40df29a8b1a6cc75b8641543c63097e6b9095 --pr 4108`: `GREEN 50b40df29a8b1a6cc75b8641543c63097e6b9095 pending: none red: none`, rc 0. No owed red is red. The packet's `head-ready` refusal is its own GraphQL read; the direct classify read is GREEN.
- RESULT merge: `git merge-tree --write-tree origin/main 50b40df29a8b1a6cc75b8641543c63097e6b9095`: exit 0, tree 4abe5951bb; no conflict.
- RESULT fix-reverted: with `probe_install`'s `measured_heat=metered or flow_heat` reverted to `measured_heat=metered`, `tests/features_inputs.py` reads `5 of 30 FEATURE CHECKS (inputs) FAILED`, the three new reader checks among them (ev/fix_reverted_measured_heat_widening.txt). No new pinned check passes with the widening reverted.
- RESULT can_duty_cycle equivalence: `InstallCapability(...).can_duty_cycle()` over every combination of `on_off`, `frequency`, `measured_power` and every subset of {switch, setpoint, frequency, other}, 128 rows, merge base f6ac703681 against the head: 0 rows differ (ev/can_duty_cycle_equivalence.txt). This matches the body's 128-row figure.
- RESULT can_duty_cycle mutants (ev/hand_mutants.txt): `"frequency" in self.writes` dropped: killed by the new `tests/features_inputs.py` check `a frequency write alone duty-cycles a switch-plus-setpoint surface; without it that surface cannot`, which is what the body states. `not` dropped from the subset operand: killed by the same check. `self.frequency` dropped: survives `tests/features_inputs.py` but is killed in `tests/features.py`'s `#1955 planner power on an unmetered install` block: `the probe reports a fully metered install only when power and frequency are both present` is ok at the head and FAIL on the mutant (ev/features_1955_block_head.txt, ev/features_1955_block_mut_drop_self_frequency.txt; both runs stop on a later NameError because `--emit-prelude` timed out, and the check sits before that error). Ledger pins `can_duty_cycle CMP_BOUND/RETURN_DEL 4834b6ce` key the rewritten line.
- RESULT vacuous_probe (round note): `FAIL -- rule A 0, B 0, C 1`: `config_flow.py:3524 LINE_REVERT UNMEASURED` (ev/vacuous_probe.txt). This is the same line the body proves at `config_flow.py:3521`. The body explicitly anchors that figure at the authored head measured on origin/main 37086c73d8, and the line has since shifted by three in main merges. This seat re-ran it at the head: `PROOF custom_components/heatpump_optimizer/config_flow.py:3524 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit` (ev/mutant_config_flow_3524.txt). It is killed, so it is not mutation-vacuous.
- RESULT kernels: `cloud-setup.sh --kernels` running `tests/features_inputs.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels_features_inputs.txt).
- RESULT D12: the delta reaches no new axis. The three new checks add the {flow, both probes, power} row and its frequency arm to the COP learner column, each with a thermal-entity twin and a one-probe-short twin, which is the null control. `can_duty_cycle` is unchanged on all 128 surface rows. The design's matrix, accepted in round 1, otherwise stands.
- RESULT untouched: `VERSION`, the manifest, `RELEASE_NOTES.md` and both claim files are empty three-dot against merge base f6ac703681. `python3 tests/structure.py` at the head: `STRUCTURE RATCHET PASSED`, and no budget is raised three-dot.
- Not re-derived by this seat: the archscore dS, the cpu_ratio replay pairs and the `comment_ratchet` counts. CI's `arch-score`, `tests / replay` and `tests / fast` lanes are green at this head.

## Notes

- Note: figure: the body's `config_flow.py:3521 LINE_REVERT` proof names the authored head's line number; at this head the line is `:3524`, which this seat re-proved killed (ev/mutant_config_flow_3524.txt). The figure is accurate at its stated anchor. Carry: dismissed: evidence, not a finding
