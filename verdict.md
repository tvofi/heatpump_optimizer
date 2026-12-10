Fix review: merge 63983fe647f2eca14d4d534fd5fae617195c0c1d

bus-nonce: af9e74995296989012b2f8c6812ba175
pending-ci: gate

## Findings

none

## Evidence

- Round 2, a delta review over the blocked head d2d0118e15ef5c7444a5db799582ce8d8aa8fe6f (`review_carry.py` prints FRESH-REVIEW). The PR's own delta is ce2d7b423c (failing rows), a4cacf7c98 (`price_model.is_iso_day`, which `store.py`'s `day` kind now calls), and mutation-ledger pins 0d638331df, 3a451a6dbd, e351bc5a9c and b93482d32b. Everything else in the range is origin/main merges. Head reviewed: 63983fe647f2eca14d4d534fd5fae617195c0c1d (`ev/HEAD.txt`). The live head re-read over REST matches it (`ev/live_head.txt`).
- The previous block is resolved. `is_iso_day` admits a value only when it equals `date.isoformat`'s text, so `2026-1-5` is now dropped and no real day is evicted. The store's `day` domain uses the same predicate. The remedy the block asked for (a `_a6_kept_arm` row planting a non-padded day in both seen-sets) is in place, with an ISO week date row and a full-seen-set eviction row added.
- Widened per step 12 to the store's `day` kind (`store.py:255`), because it now refuses values it used to admit (ISO week dates). The risk checked: a writer that stores days in a form other than isoformat would lose them on load. No `custom_components` writer uses `strftime("%Y-%m-%d")` or any other day spelling. The only `strftime` writers are `%Y-%m` month keys and display text. No stored value an earlier release wrote is newly refused.
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` at the head prints `ALL 134 FINITE BOUNDARY CHECKS PASSED` and `RESULT day_rule_corpus=33983 count`, matching the body (`ev/finite_boundary_head.log`).
- Body null control re-derived with the arm's generator against d2d0118e's two rules: `_is_day` disagrees on 3022 values (first `2000-1-1`), the old store `day` rule on 1618 (first `1999-W52-6`), as the body states (`ev/null_control_rederive.txt`).
- Reviewer's hand mutants, each killed for the stated reason:
  - `strptime_rule` (`is_iso_day` back to `_is_day`'s strptime): 3 of 134 fail, among them the kept-arm rows (`2026-1-5` kept, `2025-01-01` evicted) (`ev/mutant_strptime_rule.log`).
  - `store_old_day` (store `day` back to `len == 10 and fromisoformat`): 2 fail, the ISO-week row and `shared=` (`ev/mutant_store_old_day.log`).
  - `no_roundtrip` (drop `.isoformat() == value`): 3 fail (`ev/mutant_no_roundtrip.log`).
  - `qdays_loose` (quarter seen-set filter only `isinstance(str)`): 1 fails (`ev/mutant_qdays_loose.log`).
- Round-note vacuous probe: `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0 (18 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.log`).
- Kernels: `cloud-setup.sh --kernels` running `tests/finite_boundary.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels_finite_boundary.log`).
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED (`ev/structure.log`). No budget file is in the PR's own delta.
- `git merge-tree --write-tree origin/main <head>`: rc 0 (`ev/merge-tree.txt`). origin/main is the head's merge base, 6ece58f66e.
- VERSION, the manifest, the RELEASE_NOTES.md heading and both claim files are untouched three-dot (`ev/untouched.txt`, empty).
- D12: the delta changes a stored-day parse predicate and reaches no D12 axis. The absent rows (`_A6_ABSENT`) are unchanged, which is the null control for an install that does not populate the subtree.
- CI: `merge_train.py classify 63983fe647 --pr 4221` printed `WAIT ... pending: gate red: none` on every poll from about 11:01 to 11:31 UTC (`ev/classify.log`). The head was unchanged at 11:31 (REST).
- Red checks: the body answers `tests / mutation` (a stale pin, cured at b93482d32b, detector `ci_predict.py` inside prepr) and `governance / instrument-self-tests` (merge-base red, not owed). This checks that the trigger was answered, not the answer. The check runs at the head hold no failure (`ev/check_runs.txt`).
- Not re-derived: the body's base-side `ALL 131` figure and the archscore `dS` lines.
- The review packet's `head-ready` refusal came from its classify read over GraphQL (403 in this session). The live head was read over REST instead.
