Fix review: blocked 22cf2576f590139f11cb6e6973a7e020fd7e55a0 mutation-vacuous: 35 rule-C line reverts unanswered in the body, 4 measured killed

bus-nonce: f0cef7f34a52feb5d1cdd0bf9c87bdde

## Block

Round 2. This is a later round over the reviewed head 89c63c1f74, so the packet's `## Review scope` reads `delta`.

The previous verdict's only finding is not resolved. It blocked as mutation-vacuous because 36 rule-C line reverts went unanswered.

At this head, `vacuous_probe.py --head 22cf2576f590139f11cb6e6973a7e020fd7e55a0 --base 12c3eaaad8` (the merge base) is run against the PR body as it reads at this head. It prints `VACUOUS-PROBE: FAIL -- 13 changed production file(s); rule A 0, B 0, C 35 (35 line revert(s), 0 hand-owed)` (ev/vacuous_probe.mergebase.log).

The count went from 36 to 35 because of commit 704b86c8b9, which removes the heat_energy.py:497 site. The body's `## Mutation proof` is unchanged from the reviewed head. It still answers the lines as a group ("each answered by that head's own `## Mutation proof`"), with no per-line `<file>:<line> LINE_REVERT` killed-by result or disposition. By the round note, an unanswered line is a mutation-vacuous block for a reviewer.

Commit 3c42179e56's message claims kills at dhw_learning.py:520, :697, :737 and coordinator.py:6436. I measured all four killed (see Evidence), but the body does not record them, so the probe still reads them as unanswered.

The 35 unanswered reverts, as the probe names them at this head:

config_flow.py:1930, config_flow.py:1931, config_flow.py:3531, coordinator.py:1133, coordinator.py:1221, coordinator.py:3337, coordinator.py:3929, coordinator.py:5304, coordinator.py:5339, coordinator.py:5341, coordinator.py:5359, coordinator.py:5360, coordinator.py:5367, coordinator.py:5395, coordinator.py:6436, coordinator.py:6675, coordinator.py:7757, coordinator.py:7758, coordinator.py:7759, coordinator.py:7791, coordinator.py:9206, dhw_learning.py:498, dhw_learning.py:499, dhw_learning.py:520, dhw_learning.py:697, dhw_learning.py:737, flow_meter.py:227, flow_meter.py:241, heat_energy.py:479, optimizer.py:2596, optimizer.py:4113, optimizer.py:4122, optimizer.py:5282, thermal_model.py:1391, thermal_model.py:1392.

No survivor was measured, so this block lists line reverts the body leaves unanswered, not survivors.

Remedy: record in the body a killed-by or a disposition for each `<file>:<line> LINE_REVERT`. Start with the four measured below. Then re-run the probe until it prints C 0.

## Findings

(none beyond the block)

## Evidence

- RESULT head: the live PR head reads 22cf2576f590139f11cb6e6973a7e020fd7e55a0 over REST (`pulls/4206 .head.sha`), and the body's `## Head` names it (ev/HEAD.txt, ev/body.head.md).
- RESULT delta 89c63c1f74..22cf2576f590139f11cb6e6973a7e020fd7e55a0: there are three first-parent merges of origin/main or the code head, plus two authored commits:
  - 3c42179e56 is tests only: +22 lines in tests/features_model.py.
  - 704b86c8b9 changes custom_components/heatpump_optimizer/heat_energy.py:497. `observe_cycle` now passes `heat.value if heat.ok else None` instead of `heat_kwh`, which is assigned from that same expression one line above. Between the two lines, nothing reassigns `heat` or `heat_kwh`, and the line below still reads `heat_kwh`. Behaviour is unchanged, and this delta puts no reviewed code at non-obvious risk, so the scope is not widened.
- RESULT claimed kills: I drove the probe's own spec (ev/spec.json, from `--spec-out`) with a driver I built as the reviewer (ev/drive4.log). I reverted each line at this head and ran `PYTHONPATH=tests/hastub python3 tests/features_model.py`, whose baseline is `ALL 116 FEATURE CHECKS (MODEL SEAM) PASSED` (ev/features_model.head-baseline.log). Each revert exits rc=1:
  - coordinator.py:6436 — AttributeError, `set_cooling_rate` absent
  - dhw_learning.py:520 — AttributeError, `apply_cooling_rate` absent
  - dhw_learning.py:697 — AttributeError, `_standby_rate` absent
  - dhw_learning.py:737 — AttributeError, `_standby_rate` absent

  These kill because the base text names methods the StandbyCooling split removed. I did not check whether they died before 3c42179e56's tests existed.
- RESULT merge: `git merge-tree --write-tree origin/main 22cf2576f590139f11cb6e6973a7e020fd7e55a0` exits 0, so there is no conflict (ev/merge_tree.log).
- RESULT CI: `merge_train.py classify 22cf2576f590139f11cb6e6973a7e020fd7e55a0 --pr 4206` prints `WAIT 22cf2576f590139f11cb6e6973a7e020fd7e55a0 pending: gate red: none` (rc 3; ev/classify.1.log). I did not wait for CI because this verdict is a block. Inside the packet, `head-ready` read classify as unreadable, because the packet reaches it over GraphQL. Run directly over REST, classify reads WAIT.
- Not run, because the block came first: steps 2–4, 6 and 14, as in the previous round.
