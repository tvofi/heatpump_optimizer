Fix review: merge 16f883df0a0bda82bd17d09015858a187d465492

bus-nonce: 58d201ce5d19230d268a0b031c47a7c3
pending-ci: gate

Round: second review of #4179. It is a delta round over the reviewed head 66b9d50cc3d1f745896a2d4ad3cf8475d522c4ea. `review_carry.py 66b9d50c 16f883df` printed FRESH-REVIEW, because 234921a2 is not the automatic merge of its parents. The scope is the packet's `## Review scope: delta`.

## Evidence

- RESULT: the head is 16f883df0a0bda82bd17d09015858a187d465492 (REST `pulls/4179` .head.sha), and the body's `## Head` names it. `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- RESULT: `git merge-tree --write-tree origin/main 16f883df` exits 0 with origin/main at dc0facbae733, which is also this head's merge base, so there is no conflict (ev/mergetree.txt).
- The PR's own diff, before and after (ev/own_diff_delta.txt): I compared `git diff 2d1d24a4...66b9d50c` with `git diff dc0facba...16f883df`. In `custom_components/` the only change is two context lines from main (#4202 added `source_report = fuel_report(...)`, and main dropped a `power_schedule=` argument), so the PR's production hunks are byte-identical. The other changes are these:
  - `tests/closures.json` now lists main's two new round-11 harnesses, and optimality's recorded seconds changed.
  - The structure budgets were re-recorded on main's numbers. They only move down: `class_excess_loc` 16946 to 16935, `module_excess_loc` 21577 to 21574.
  - The deletion of `survivor_triage/.../_build_space_power_caps.CMP_BOUND.934404a3.json` is earned. Main's #4232 added that file for the line `if extra.size < n_steps:`, and this PR's np.pad payment deletes that line (absent at the head). No equivalent mutant survives on the replacement line.
- Widening, by step 12. The production that main merged in reaches the reviewed fix in one place: #4202's priced second source (`second_source` with `source_cost`), whose cost now enters the objective at the Off steps the fix adds. The new D12 row is clamped caps with a priced second source. I probed it myself with a reviewer-built instrument, ev/probe_x2.py (golden house, p_min 3.0, p_max 3.5, cap 2.1, source capacity 2 kW, cost 0.10 and 2.0). It printed over=0, sub=0 and breach=2.508, identical to the C0 no-source row, and the no-cap null showed no breach. In this house the source drew 0 kWh in every arm, the uncapped one included, so the probe confirms the invariants with the source configured but does not exercise its dispatch (see Findings).
- RESULT: under every kernel (`cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_plan.py`): `cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, ALL 241 FEATURE CHECKS (PLAN SEAM) PASSED (ev/kernels.txt).
- Reviewer's mutants at this head, each in its own worktree with tests/features_plan.py:
  - lr4174 (`caps=h.power_caps_extra`): 1 of 241 FAILED, "a step capped under p_min publishes idle_fuse on both channels".
  - lr4183 (`_dhw_reason_list` without `idle_caps`): TypeError, killed.
  - lr5346 (`changed = False`, the floor binding reverted): NameError on the V3 row, killed.
  - Each fails for the reason the fix states (ev/mutant_lr*.log).
- vacuous_probe (proto/vacuous-probe) with `--base dc0facba --body <live body>` printed `FAIL ... rule A 0, B 0, C 3`, which is the three line reverts at 4174, 4183 and 5346 (ev/vacuous_probe.txt). The body records these as 4175, 4184 and 5347, the line numbers before the latest main merge removed one line above them. The line 2607 match shows the probe reads them. I ran those exact three line reverts and each is KILLED (above). Rule C's demand is a measurement, and it is met, so no mutant is vacuous. The round note says a reviewer blocks on any printed rule line. fix-review.md defines `mutation-vacuous` as a mutant that survives, and C5 makes a stale record a note. I follow the contract and record the round-note half as pending owner confirmation (Notes).
- RESULT: `tests/structure.py` printed STRUCTURE RATCHET PASSED. `tests/env_drift.py --all` printed NO UNCLAIMED DRIFT: 56 scenario(s) and NO STALE FIXTURE (ev/structure.txt, ev/env_drift.txt). VERSION, the manifest, RELEASE_NOTES.md, tests/golden/ and both claim files are untouched in the three-dot diff.
- Previous verdict's findings: one Follow-up, the opt-in envelope cap on an on/off pump, carried to R11-D12-clamped-floor. The packet's carry_audit reads it resolved on origin/handoff/audit-r11-roster. It is unchanged by this delta and is restated under Findings.
- CI: classify was polled from 13:44 to 14:47 UTC and read `WAIT 16f883df0a0bda82bd17d09015858a187d465492 pending: gate red: none` throughout (ev/classify.log). The `gate` run that concluded failure (job 150629656730) printed `FAIL run(s) [48972125817] at this head are still being judged; their gate decides`, which is a premature evaluation, not a test red. `tests / coverage-ratchet` and `tests / graders-head-copy` were still queued or in progress. Every other required context is success at this head, `tests / mutation` and `tests / replay` included. No owed red has been answered or is due yet. The body's `## Red checks` answers the earlier reds (features freeze, closures, nightly-status, mutation).
- Not re-run, citing CI: the gate, the mutation table, replay and arch-score (arch-score / arch-score success at this head).

## Findings

- Follow-up: clamped caps with #4202's priced second source is a D12 secondary-heat sub-row that became reachable only through this head's merge of main. tests/features_plan.py's X1 covers unpriced `external_heat_kw` only. The reviewer's probe ev/probe_x2.py holds the three invariants with the source configured, but the source dispatched 0 kWh in the golden house, so whether the fix's Off steps hand heat to a priced source correctly (the fuel cost and breach accounting) is untested. A row where the source actually runs belongs with the group's next matrix. Carry: R11-D12-clamped-floor
- Follow-up: on an on/off install with *Plan within measured heat pump capacity* on, a learned envelope cap under the compressor floor plans the pump off at those steps (row src-env), with the breach reported. This is restated from the previous verdict and is unchanged by the delta. The `_capacity_caps` floor item should merge before the stamp that would release this, or that stamp's notes should state the behaviour. Carry: R11-D12-clamped-floor

## Notes

- Note: stale-figure: `## Mutation proof`'s latest block names the line reverts as 4175, 4184 and 5347. At this head they are 4174, 4183 and 5346, so vacuous_probe reads rule C 3. They are re-measured KILLED above, and the body's line numbers want re-taking at the next touch. Carry: dismissed: paperwork measured by the reviewer at this head; no later stage reads it
- Note: pending-owner-confirmation: the ROUND NOTE (orchestrator 2026-12-05) asks a reviewer to treat each printed vacuous_probe rule line as a mutation-vacuous block. fix-review.md step 1 and C5 define that class by a surviving mutant, and a stale record as a note. I did not block on the stale-line rule C lines whose mutants I measured killed. Carry: dismissed: a contract question for the owner, recorded here per CLAUDE.md's rule on another agent's instruction
