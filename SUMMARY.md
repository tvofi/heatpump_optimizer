STATUS: FINAL

# R12 pre-intake — D14 slice 3 of 3 (seat D14-s3, axis `nightly-replay`, steps M1–M5)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree. Harnesses run from the export root with `PYTHONPATH=tests/hastub`.

## Slice
`scopes.json` gives D14 a `seats` map: s1 (i=0), s2 (i=1), s3 (i=2). Slice k=3 owns i mod 3 = 2, i.e. **s3**.
`python3 tools/audit/check_scopes.py --repo . --ref 20d2f3a9 --seat D14-s3` prints one cell: `M1+M2+M3+M4+M5  nightly-replay  (any file)`.

## Universe and coverage
- Class ledger at axis value `nightly-replay`: `python3 tools/audit/enumerate.py d14-classes --status nightly-replay` → REFUSE, zero items (rc 2). No class in `bugclasses.json` carries that status, so **universe=0 examined=0** on the ledger enumerator.
- The axis read as the replay lane itself (the stop rule's "no new invariant break in the nightly replay"): enumerator `sed -n 1,100p tests/replay.py | grep -oE '^``[a-z_]+``' | tr -d '`'` → finite, unit, no_default, agreement, cycle, away, not_frozen, cycle_cost. **universe=8 examined=8**, each on both committed fixtures (`ls tests/replay/*.json` → universe=2 examined=2).
  - M4 (new invariant break): full lane `PYTHONPATH=tests/hastub python3 tests/replay.py` at the baseline: `ALL 224 replay checks PASSED`, wall 1506 s (provisional timing, shared box); install-away.json 16 cycles/85 entities, synthetic-dhw-only.json 48 cycles/84 entities. Log: `dev/audit/rounds/round12/D14/k3/replay_full_baseline.txt`.
  - M2/M3 (detector reach): what the 8 invariants do not see, probed by `dev/audit/rounds/round12/D14/k3/replay_metadata.py` (wraps `replay.sweep`, runs `replay.run_fixture` in-process) with one-line production re-introductions.

## Findings: 2 (findings.jsonl)
- D14-k3-1 (medium): state_class never judged; planted monetary/measurement → metadata 0→3, replay 0→0; planted falling TOTAL_INCREASING → 0→4, replay 0→0.
- D14-k3-2 (low): `UNITS_FALLBACK` lacks temperature_delta, so 3 published sensors' units are unjudged under the hastub; planted wrong unit → replay unit 0; with the one-line table row → 23; null control (row, no defect) 0.

DX0 (owner-only) findings: 0.

## Non-findings (held)
- finite, unit, no_default, agreement, cycle, away, not_frozen, cycle_cost: each `ok` on both fixtures and on its `control:*` arms in the baseline lane (controls ok: finite 1, unit 1, no_default 4, agreement 4, cycle 20, away 7, not_frozen 4, cycle_cost 20).
- state_class legality and TOTAL_INCREASING monotonicity at the baseline: 0 offenders on both fixtures (harness, --step-minutes 60).
- Cost grading of install-away.json: `class None` in the lane log is the un-class-keyed path (`class_budget` → `COST_BUDGETS`), graded, not skipped.
- Button entities skipped by `sweep` (no native_value/is_on): stateless, not applicable.
- unit_unjudged binary classes heat/problem/window: unitless, not applicable.

## Coverage gaps
- Learned-state restore: every fixture starts from a fresh install (no `.storage`), so store-load seams (open classes N-restore-race, N-future-clamp) are outside what the replay drives; lead only, no harness built.
- install-away.json probed with the metadata harness at --step-minutes 60 only (the lane's own 30-min step was run once, in the full baseline lane).
- No pre-fix re-find was run: neither finding's class has a ledger instance located in the replay.
