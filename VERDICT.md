Fix review: merge a029a80a8a64705587c1e0958e2e356cd327f504

bus-nonce: 193dd41d15709766be7d1780f47fb23f
pending-ci: arch-score / arch-score, budget-raise-gate / budget-raise-gate, governance / env-matrix, governance / instrument-self-tests, governance / policy-docs, governance / wave-script, hassfest / hassfest, tests / briefs, tests / closure-scope, tests / mutation, tests / nightly-status, validate / validate-hacs, codeql / Analyze (python)

Round 1 (first review of #4080; full scope).

## Evidence

- Head reviewed: a029a80a8a64705587c1e0958e2e356cd327f504, the PR's live head; current merge base d81251b243. The body says it measured at 70f8a4579a on base 6c57eb2ee6; `review_carry.py 70f8a457 a029a80a` prints `CARRY` (the only later commits are a main merge and the delivery row), and every figure below was taken again at this head and this base.
- Merge with main: `git merge-tree --write-tree origin/main a029a80a` exits 0, so it merges cleanly.
- Roles current: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty.
- Step 1, the mutation proof, re-run by hand. Each mutant is one line of `store.py` reverted; the closure is `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`.
  - L619 (`_slots` whole= removed) is killed: `manual_plan:dhw_slots costs 4 other leaves, declared cell-only (recorded 0)`. Evidence: ev/mut-L619.txt.
  - L620 (`slots/#/*` whole= removed) is killed: space_slots/#/start and /#/end each cost 4. Evidence: ev/mut-L620.txt.
  - L621 (`expires_at` whole= removed) is killed: expires_at costs 4. Evidence: ev/mut-L621.txt.
  - No mutant survived.
- Step 14, a planted gaming move on the same instrument. Adding `whole=_COMMAND` to `created_at` as well, with nothing improved, is refused: `every whole= declaration is used ... unused=['manual_plan:created_at']`. Evidence: ev/mut-created_at_whole.txt. So the instrument rejects over-declaration both ways, and the drop in `domain_cell_spent` comes from the declaration, not from the instrument. Removing the store change while keeping the deleted entries turns the test red (the three mutants above).
- Step 2, the figures re-derived with Arm 6 of `tests/finite_boundary.py`. Evidence: ev/fb-base.txt and ev/fb-head.txt.
  - `RESULT domain_cell_spent`: 86 → 82.
  - `domain_whole_fields`: 78 → 82.
  - `domain_cell_fields`: 208 → 204.
  - `domain_cell_refused`, `domain_whole_unused` and `domain_refused` are 0 at both ends.
  - `ALL 127 FINITE BOUNDARY CHECKS PASSED` at both ends.
  - Every figure matches the body.
- Step 3, the null control for the unprobed fields. This scratch probe is mine, not the finder's: ev/probe_manual.py and ev/probe_manual_output.txt. Run through `ManualOverride.from_dict` at the head:
  - A valid plan is kept.
  - A dhw slot start or end of "x" raises `ManualPlanError`.
  - `space_slots` of {"a":1}, "x" or 7 raises, and `dhw_slots` of {"a":1} raises.
  - `expires_at` of "x" raises.
  - `created_at` of "x" is kept as None, so leaving it cell-only is right.
  - `coordinator.py:8254-8263` catches `ManualPlanError` and saves `{}`, which discards the plan whole. That matches the body's account and the `_COMMAND` text.
- Step 6, the class. The `manual_plan` domain has six field patterns: `space_slots`, `dhw_slots`, `{space,dhw}_slots/#/{start,end}`, `expires_at` and `created_at`. Every one is either declared `whole=` or is `created_at`, which the body handles. All of them sit in one store, so this is a one-seam class, and the other parts of the design carry the rest of the 82 entries (carry 0, pending).
- Step 4, claims. Neither claim file and nothing under `tests/golden/` is touched. `env_drift.py --all` timed out locally at 200 s (ev/env_drift.txt, the tail only). The diff only changes `DOMAINS` declarations, which the solver does not read, so I rely on CI's golden lane.
- Step 5, versions. `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched (an empty diff).
- Structure and architecture: `tests/structure.py` prints STRUCTURE RATCHET PASSED, and `archscore/score.py --diff d81251b243` prints `Architecture score: dS +0.0000 NULL`. Evidence: ev/structure.txt and ev/archscore.txt.
- Step 15, architecture: the diff is declaration-only, with no loader edit, as the approved design's section 6 requires.
- Step 16, actuator writes: the diff adds no refusal on an actuator write.
- Step 10, forward-carry: the body has none and names none owed beyond the design's own pending parts.
- CI: classify still prints WAIT after about 30 minutes of polling (last line: `WAIT a029a80a8a64705587c1e0958e2e356cd327f504 pending: gate red: none`). Every required job was still queued at the last check-runs read, so I returned the verdict with `pending-ci` (ev/classify.txt, ev/poll.log).
- Red checks: none at this head.
