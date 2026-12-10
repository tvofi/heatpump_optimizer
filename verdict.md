Fix review: merge 782feace5062c415d74a3e4b1ed3addad3333781

bus-nonce: 2f532c00ec9778db9aa754b6d9f825f3
pending-ci: gate

## Findings

none

## Evidence

- Round: second, a delta review over the reviewed head d2d0118e15ef5c7444a5db799582ce8d8aa8fe6f (`review_carry.py`: FRESH-REVIEW). The scope is the PR's own delta: commits a4cacf7c98 (production: `price_model.is_iso_day`, store `day` kind), ce2d7b423c, fd89ca0adc and 59d12fde31 (tests), plus mutation-ledger pins and main merges.
- The previous block is resolved. `price_model._is_day` (strptime) is replaced by `is_iso_day` (`date.fromisoformat(v).isoformat() == v`). The store's `day` kind now calls `is_iso_day`, so the loader and the domain apply one rule. `tests/finite_boundary.py` plants `2026-1-5` and `2026-W01-1` (`_A6_LOOSE_DAYS`) in both seen-sets and in a full seen-set. A generated corpus check asserts that the rule admits exactly the writer's days and that the store's day domain is that rule.
- Head reviewed: 782feace5062c415d74a3e4b1ed3addad3333781 (`ev/HEAD.txt`). The live PR head over REST `pulls/4221` matched it at review.
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` at the head: `ALL 134 FINITE BOUNDARY CHECKS PASSED` (`ev/finite_boundary_head.log`).
- Reviewer's hand mutants, each in its own worktree at the head, all killed for the stated reason:
  - m1: `is_iso_day` reverted to the old strptime rule. 3 of 134 failed: the seen-set row keeps `2026-1-5` and evicts `2025-01-01`, the conjunct row "day refuses a non-padded date strptime reads", and the corpus row (`ev/mutant_m1.log`).
  - m2: `is_iso_day` as `fromisoformat` only, with no isoformat round-trip. 3 of 134 failed: `2026-W01-1` kept and a real day evicted, plus week and compact dates (`ev/mutant_m2.log`).
  - m3: store `day` kind reverted to `len 10 and fromisoformat`. 2 of 134 failed: the shared-rule corpus row, `shared=['1999-W52-6', ...]` (`ev/mutant_m3.log`).
- Production-delta risk check (fix-review.md step 12, `custom_components/heatpump_optimizer/store.py` `day` kind). The stricter domain also governs `promises/~`, `score_day/day`, `price_tiles/*/days/#/day` and duty_switch `first_day`/`last_day`. Risk examined: a stored value the old domain accepted that the new one refuses would quarantine a real record. Every writer stores `date.isoformat()` text:
  - accuracy.py:226 (`local.date().isoformat()`)
  - coordinator.py:10279 (`when.date().isoformat()`)
  - price_tiles.py:266 (`today.isoformat()`)
  - duty_switch.py:252-253 (`.isoformat()`)

  So the only values newly refused are 10-character ISO week dates, which no writer produces. No risk found. The writer trace was a subagent locate, spot-checked against the grep at duty_switch.py:252-253 and price_tiles.py:270.
- Round-note vacuous probe: `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0 (18 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.log`).
- Kernels, `cloud-setup.sh --kernels` running `tests/finite_boundary.py` in a clean worktree: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels_finite_boundary.log`).
- `tests/features.py` at the head: `ALL 6461 FEATURE CHECKS PASSED` (`ev/features_head.log`). The previous round's mutant run printed 6462. That count was taken at d2d0118 under a reviewer mutant, before fd89ca0adc's in-place consolidation and the main merges, so the two counts are not comparable. I did not re-derive which change moved the count.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED (`ev/structure.log`).
- `git merge-tree --write-tree origin/main <head>`: rc 0, no conflict (`ev/merge-tree.txt`).
- VERSION, manifest, RELEASE_NOTES.md and both claim files are untouched three-dot from the merge base (`ev/untouched.txt`, empty).
- CI: `merge_train.py classify 782feace5062c415d74a3e4b1ed3addad3333781 --pr 4221` printed `WAIT 782feace5062c415d74a3e4b1ed3addad3333781 pending: gate red: none` on every poll from 21:10 to 21:39 UTC (`ev/classify.log`). The check-runs API showed most lanes still queued. `tests / nightly-status` is red; it is not in the `owed-reds` set, so it is owed no answer and blocks nothing. Returned with `pending-ci` per the brief.
- The review packet's `head-ready` refusal came from its classify read over GraphQL, which returns 403 in this session. The live head and checks were re-read over REST instead.
