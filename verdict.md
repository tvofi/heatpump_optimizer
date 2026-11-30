Fix review: blocked 44b9da037abf967cfac030cfb97f608457b50c10 red-head: classify reads RED at this head (gate: tests/mutation red, repaired only at e68b886e615d42caca8060f6fca77412d24cd432); the code review below is clean

bus-nonce: 447267dad75cf0fb58b29859dd70b38b

## Block

`merge_train.py classify 44b9da037abf967cfac030cfb97f608457b50c10 --pr 3984` reads `RED 44b9da037abf967cfac030cfb97f608457b50c10 pending: none red: gate` (ev/classify_final.txt), and a red head takes no `merge` verdict (C8). Two reds are behind it:
- `tests / mutation` failed at this head on the 54 unpinned sites the diff adds.
- `gate` concluded `FAIL run(s) [46518049726] at this head are still being judged; their gate decides`.

`mutation-autofix` repaired the mutation red in e68b886e615d42caca8060f6fca77412d24cd432, a commit adding only `tests/mutation_ledger/killed_by/` rows. That moved the head, so this SHA can never turn green, and a red never carries.

Every step of the code, test and harness review below passed at 44b9da03. `review_carry.py 44b9da03 e68b886e` prints CARRY. A review dispatched at e68b886e owes only its delta (the ledger rows) and its live required checks.

## Red checks

- `tests / mutation`: answered in the body's `## Red checks`: cheaper detector `ci_predict.py --only mutation`, with the pins left to the bot under `ci-autofix.md`.
- `budget-raise-gate / budget-raise-gate`: answered in the body; the owner's approval is owed (note below).
- `gate`: aggregates the two above. Its log reads `FAIL run(s) [46518049726] at this head are still being judged; their gate decides`.

## Round

Round 1: no earlier `Fix review:` verdict on #3984, and no `probe/rev-3984*` ref.

## Notes

Note: approval-owed: `budget-raise-gate / budget-raise-gate` is red at 44b9da03 and e68b886e because the diff raises `dev/governance/config/policy_budgets.json` `dev/governance/dimensions/D15.md` 824 -> 832, and edits step 5 of `D15.md`, a policy file. It merges only on the owner's approving review at the head. The body's `## Raise justification` lists three payments refused and the line `Architecture score: dS -0.0012 WORSENS`. My check: `policy_lint.mjs --budgets` at the head reads `D15.md` 832/832, so the file sits exactly at the raised cap. The archscore reads no policy file, so no code payment can buy this line.
Note: head-moved-by-bot: the pull request's head is now e68b886e615d42caca8060f6fca77412d24cd432, one commit `ci: pin killed mutants` (mutation-autofix). Every path in `git diff 44b9da03 e68b886e` is under `tests/mutation_ledger/killed_by/`, and `review_carry.py 44b9da03 e68b886e` prints `review_carry: CARRY`. `review_packet.py` refused `moved-head` for that reason; the packet was still written (ev/review_packet_head.txt).
Note: mutation-answered: `tests / mutation` is red at 44b9da03. The body's `## Red checks` names it, with its cheaper detector (`ci_predict.py --only mutation`), as the `UNDER-SCOPED`-class repair `ci-autofix.md` assigns the bot. `mutation-autofix` concluded success and produced e68b886e.

## Evidence

- RESULT head-reviewed: worktree detached at 44b9da037abf967cfac030cfb97f608457b50c10 (ev/HEAD.txt). The body's `## Head` names that SHA as the merged head.
- RESULT role-current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` prints nothing.
- RESULT merges-cleanly: `git merge-tree --write-tree origin/main 44b9da03` exits 0 (ev/merge_tree.txt). The same holds at e68b886e.
- RESULT untouched: the three-dot diff touches no `VERSION`, no `manifest.json`, no `RELEASE_NOTES.md`, nothing under `tests/golden/`, and neither claim file. No golden fixture moved, so `env_drift.py --all` has nothing to compare.
- RESULT suite: `PYTHONPATH=tests/hastub python3 tests/debug_collect.py` prints `ALL 194 DEBUG COLLECT CHECKS PASSED`, rc 0. Its `FAIL a16:` lines are `check_a16`'s planted inputs (ev/debug_collect.txt). `tests/guard_pins.py` rc 0 (ev/guard_pins.txt). `tests/structure.py` prints `STRUCTURE RATCHET PASSED` (ev/structure.txt). `policy_lint.mjs --budgets` rc 0 (ev/policy_budgets.txt).
- RESULT mutation-proof re-run (step 1): `python3 dev/audit/harnesses/r11_cycle_p2_mutants.py` at the head prints `RESULT null failing=0`, `RESULT generator_null failing=0` and `RESULT mutants=14 survived=0`, as the body states (ev/r11_mutants.txt).
- RESULT own mutants, at production lines the body's harness does not draw (each built by ev/mutant_build.sh in a `git archive` copy of the head):
  - M1, `diagnostics` returns `{**sections, "debug": bundle}` without the final `redact`: `debug_collect` fails 2 named checks, "Download diagnostics carries none of the values its redaction removes …" and "planted in the trace's inputs, the entry's name, a full-precision coordinate … appear nowhere in the download's trace …". KILLED.
  - M2, the `trace/#/cols/~` and `trace/#/cols/*` domain line deleted from `store.DOMAINS`: 3 checks fail, among them "a reload keeps the stored trace block …". KILLED.
  - M3, the `lifecycle/#/…` domain line deleted: 4 checks fail in `debug_collect`, among them "lifecycle rows: the collection's start, the unload's close and the next load …", and `finite_boundary.py` fails too. KILLED.
  - M4, `rows/#/input_health` deleted: "a cycle row carries the learner freeze, its reason and the input verdict, inside the debug store's declared domain" fails. KILLED.
  - M5, `limit = debugger.INLINE_CAP_BYTES` (the rest is not subtracted): `debug_collect` rc 1. KILLED.
  - Per-mutant fail lines are in ev/mutant_*_debug_collect_fails.txt, and run lines in ev/mutants_run1.txt and ev/mutants_run2.txt. Under M1, `tests/replay.py` hit my 900 s timeout (rc 124) and was dropped from the driver; the kill does not depend on it.
- RESULT null controls (step 3): carry 2's null is a suite check that M5 and the harness's 'diagnostics judges with the constant cap' arm both fail. Carry 5's 0.944-against-0.52 figure is `draw_map_linearity.py`'s, which I did not re-run. Not re-derived: the `d15_trace_budget.py` figures (`--bundle`, `--writes`, `--replay-null`) and `draw_map_rows.py`.
- RESULT class (step 6): the body names no finder harness ("owner report (#3106 item 4)"). It is a port plus roster carries 0 to 23, each dispositioned by index in the body. Carries 22 and 23 are non-findings with the commit that removed the text, or the existing ledger row. I found no seam outside that list.
- RESULT figures (step 8): the pin count is re-derived, not carried. The body's `## Unpinned sites` lists 54 sites, and `git diff 44b9da03 e68b886e` adds the bot's ledger rows for them.
- RESULT architecture (steps 14, 15): the body's departures from the approved note (no extracted `DrawRange` row builder, no `pass_record`) each name a measurement: `class_excess_loc` 17188 against 17183, and `coord_footprint` 2532 -> 2531. `arch-score / arch-score` is green at both heads. I did not re-run `score.py`; the dS figure is the body's and CI's.
- RESULT step 16: the diff adds no refusal on an actuator write. `debugger`, `diagnostics`, `draw_range` and `store` are read-side only.
- RESULT carries (step 10): the packet's `carry_audit` at the head prints `CARRY-AUDIT: 6 finding item(s): 6 routed, 0 unrouted, 0 bad destination(s)`. The `last_sweep` carry names R11-SEAM-learners and is written as a dismissal for the `GROUP_TOK` reason the body's `## Friction` states.
- RESULT CI at 44b9da03: `merge_train.py classify 44b9da03 --pr 3984` reads `WAIT 44b9da037abf967cfac030cfb97f608457b50c10 pending: gate red: none`. Its reds are `budget-raise-gate` (owed, the approval note above), `tests / mutation` (owed, answered above, repaired by e68b886e), `gate` (which aggregates them), and `tests / nightly-ha (2025.2.0)` and `tests / nightly-status`. Those last two are outside `merge_train.py owed-reds`. The nightly-ha failure is two upstream probes over `SensorDeviceClass.TEMPERATURE_DELTA` / `DEVICE_CLASS_STATE_CLASSES` on the 2025.2.0 image, plus the container exit they cause. The same lane passes on `stable`.
