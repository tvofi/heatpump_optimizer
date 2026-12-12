Fix review: blocked dfc73f28f6c02b6240d747fe656f93f8447c94c8 mutant-survives: the previous verdict's two survivors are unrepaired at this head; switch.py HybridSourceSwitch.is_on reading manual and coordinator.py _freeze_facts passing cooling=False each still pass tests/features_model.py

bus-nonce: 65f1c8af4fed9efecf076f4972c71dc3

Round: second review of this PR (delta over 751b441b8fb8fc353c0f822e2b55f35096576b9c).

## Block

The delta `git diff 751b441b8fb8fc353c0f822e2b55f35096576b9c dfc73f28f6c02b6240d747fe656f93f8447c94c8` is one commit, `ci: re-record closures`, touching only `tests/closures.json` (hybrid_source.py added to two closures; entities.py rc 1 to 0). It changes no production line and no test, so neither prior block is resolved:

1. `custom_components/heatpump_optimizer/switch.py:306` (`HybridSourceSwitch.is_on`): mutant `.enabled` -> `.manual` leaves `tests/features_model.py` rc=0, `ALL 178 FEATURE CHECKS (MODEL SEAM) PASSED` (ev/mutants_head.txt, ev/m1.log). Repair as before: read both switches' `is_on` at a flag state where `enabled != manual`.
2. `custom_components/heatpump_optimizer/coordinator.py:3509` (`_freeze_facts`): mutant `cooling=bool(signals.mode.cooling)` -> `cooling=False` leaves `tests/features_model.py` rc=0, 178 passed (ev/m2.log). Repair as before: a coordinator-level check with the pump signals in cooling mode asserting no hybrid row.

Baseline at the head: rc=0, 178 passed (ev/base.log). The tree was restored after each mutant (`git status` empty).

## Findings

- Note: head-note: the body's `## Head` names 751b441b8fb8fc353c0f822e2b55f35096576b9c, not this head; review_packet refuses `head-note`. Repair it with the repair commit. Carry: dismissed: paperwork, repaired in the same body update that answers the block

## Evidence

- Head measured: dfc73f28f6c02b6240d747fe656f93f8447c94c8 (ev/HEAD.txt), a descendant of the reviewed head 751b441b; merge base dc0facbae733e874449a7733d8f349964c8c68a0.
- Interpreter: venv-ci python3 with `PYTHONPATH=tests/hastub`, as cloud-setup.sh states for the suites.
- `git merge-tree --write-tree origin/main dfc73f28f6c02b6240d747fe656f93f8447c94c8`: rc=0, no conflict (ev/merge-tree.txt).
- VERSION, manifest, RELEASE_NOTES.md and both claim files: absent from the three-dot diff.
- Role files: `git diff $(merge-base)...origin/main -- dev/governance/roles/` empty.
- vacuous_probe at head: `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- The previous verdict's Residual (equivalent mutants) and its metric-paid-undisclosed note stand unchanged; the delta touches neither.
- CI: `merge_train.py classify` rc=3, `WAIT ... pending: gate red: none` (ev/classify.txt); check-runs at read: no failure, eight still queued or in progress (ev/check_runs.txt). I did not wait for it to finish, because the block is on tests and CI cannot clear it.
- Finder's harness: none named for this part; not re-run, since the delta touches no production code.
