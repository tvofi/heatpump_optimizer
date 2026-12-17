Fix review: merge 10899fbf4803fb2ef7c0668285aaf6e96938dc4a

bus-nonce: 19792486c8f0f753c2a1710edbbfd07b

Round 2 is a delta review over the reviewed head f8be1fd20f15cd2b0fd1ec0ef121188c5df45a7d. The delta (`git diff f8be1fd2..10899fbf`) is test-only: one file, `tests/replay.py`, inside `controls()`. It touches nothing in `custom_components/`, so the scope does not widen.

## Findings

- Survivors still `RED []` at this head, each equivalent. A-below-lte: `runner_class` owns ref == lo. centre-nosqrt2: `COST_DETECTION = 2.0`, so the mutant computes the same expression. cut-drop: the driver adds an unread key, which is not a code mutant. Carry: dismissed: equivalent mutants, no defect
- Note: harness-provenance: `dev/audit/harnesses/r11_replay_cost_class_rule.py` is the builder's instrument, not a finder's (fix-review.md step 9). This is unchanged since round 1. Carry: dismissed: disclosure, not a defect

## Evidence

- Previous block resolved. I re-ran round 1's own driver (`ev/mutant_driver.py`, `ev/controls_driver.py`, unchanged from probe/rev-4317-011e1e98) in a detached worktree at 10899fbf. Output is in `ev/mutants.log`. The unmutated head reads `RED []`, with 20 cycle_cost controls out of 46. All three blocking mutants are now killed by `control:cycle_cost:supersession`: B-band-all, B-mean and derive-fallback-empty. Round 1 also listed B-lo-strict, B-hi-strict, B-band-lo-incl and gap-ge-gt as survivors; each now reads red on `supersession`. drift-null-1 now reads red on `lane_prints_notice`. Every round 1 kill is still red. A-above-strict and A-above-none crash with `KeyError: 'cpu_ratio'` and are counted as killed.
- Each kill is for the stated reason, re-derived:
  - C's geometric midpoint is sqrt(1.0 x 1.8) = 1.3416, inside span 1.0-1.35.
  - C's arithmetic midpoint is 1.4, outside the span.
  - The pooled post set (min 1.0, max 1.9) gives sqrt(1.9) = 1.3784, outside the span.
  - A's midpoint is sqrt(1.3 x 1.9) = 1.5716.
  - E's midpoint (1.5) and D's (1.0) sit exactly on their span edges, because factor 2.0 projects exactly.
  - The detail at the head reads `superseded ['a1','a2','c1','c2','d1','d2','e1','e2']`. That matches `dropped | {d1, d2}`.
  - Every figure in the body's round-1 repair table matches my run.
- The two added assertions are sound pins, not gamed checks:
  - `1.0 < COST_DRIFT_NULL < COST_DETECTION` bounds the constant from both sides.
  - The band-edge set `{25.0, 27.0, 29.0}` pins the gap rule on the constructed table.
- vacuous_probe at the head prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- `git merge-tree --write-tree origin/main 10899fbf…` exits 0 with tree 1ed0cd536bd6 and `LEDGER-MERGE: resolved tests/closures.json` (`ev/merge_tree.txt`). origin/main is at 3efca419f5cf. The ciproxy merged tree is the same 1ed0cd536bd6.
- CI: the owner ruling of 2026-12-16 says to read the CI proxy's RESULT.md as this head's CI result, so I read it in place of classify. `refs/heads/ciproxy/4317-10899fbf` (55af0acd63cc) RESULT.md has head and target 10899fbf and main 3efca419, and prints `VERDICT: PASS` (`ev/ciproxy_RESULT.md`). The live check-runs at the head (`ev/check_runs.txt`) show one non-green: `tests / nightly-status` failure. That check is not in the `owed-reds` set (`ev/owed_reds.txt`), so it is owed no answer and blocks nothing. classify was not run. The packet's `head-ready` refusal comes from a GraphQL 403 in this environment, not from the head.
- Steps 4 and 5: `custom_components/`, `tests/golden/`, VERSION, the manifest and RELEASE_NOTES are untouched in the three-dot diff. No claim file moved, and no D12 axis is reached.
- The body's `## Head` names 10899fbf4803fb2ef7c0668285aaf6e96938dc4a. The PR's live head (REST) is the same SHA.
