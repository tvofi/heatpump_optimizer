Fix review: merge cc440faccaffe9f0a324a9c601e70b9e2d53dd1e

bus-nonce: rev4010-1796256981
pending-ci: gate

Round 1, full scope (first review of #4010). Audit harness and data only: `git diff 7c9ffb6...cc440fa` touches `dev/audit/harnesses/r10_advisor_steady_bracket.py`, the new day file `dev/audit/harnesses/r10_advisor_steady_bracket_day_SE4_2024-12-12.json` and `dev/programme/delivery/4010.md`; no `custom_components/` line.

## Evidence

- RESULT head: measured at cc440faccaffe9f0a324a9c601e70b9e2d53dd1e, the PR head read from the API (`ev/HEAD.txt`); merge base 7c9ffb609d = origin/main at measurement.
- RESULT role contract current: `git diff MB...origin/main -- dev/governance/roles/` is empty.
- RESULT merge with main: `git merge-tree --write-tree origin/main <head>` exits 0 (tree e1de320c2c), no conflict (`ev/checks.txt`).
- RESULT step 5: `VERSION`, the manifest, `RELEASE_NOTES.md` and `tests/golden/` are untouched by the three-dot diff (0 lines).
- RESULT step 4: no golden fixture or claim file moved, so no claim is owed.
- RESULT figures, re-run at the head in a detached worktree, `PRICES=<series> PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r10_advisor_steady_bracket.py`, outdoor flat, ERRORS 0 each (`ev/harness_*.txt`): recorded ratio mean/realised 1.634..2.959 (median 2.712), above 1.5 on 96 of 96, mean/minimum 3.170, spread 6.93, within 0.2 on 0 of 96, second figure realised within 0.01 on 96 of 96, round apart on 96; recorded_flat 1.000..1.000, 0 of 96, spread 0.00, within 0.2 on 96 of 96, round apart on 0; recorded_spread2 -29.478..97.680 (median -3.279), 8 of 96, mean/minimum -2.709, spread 13.87, round apart on 8; peaks 2.104..3.128 (median 2.759), 96 of 96, spread 6.50, round apart on 96. Every body figure reproduces.
- RESULT null control and perturbation: `recorded_flat` reads ratio 1.000 and 0 of 96 round apart; `recorded_spread2` moves it (8 of 96, spread 13.87), as the body states.
- RESULT mutation proof (step 1), the builder's (this seat's) mutant on a `git archive` copy of the head: the `_reprice` line `row["total"] = by_hour[...]` replaced by `pass` (`ev/mutant.diff`); `PRICES=recorded` then reads ratio 1.138..1.283 (median 1.238), above 1.5 on 0 of 96, spread 0.46 (`ev/harness_mutant.txt`), against 96 of 96 at the head, matching the body. The recorded series is what moves the line; not vacuous. No production line is added, so CI's `mutation` draws no mutant here (`changed_lines`).
- RESULT day file: the rows print `24 1.1272 8.0599 6.9327 3.5737`, equal to the provenance block's `spread_sek_per_kwh` and the body's mean; `_recorded_by_hour` asserts the 24 hours 0..23 each once. Not re-fetched from the source (this seat did not contact the price host); the check is internal consistency only.
- RESULT hour mapping: the fixture's `starts_at` instants are UTC (`tests/features.py` uses `tzinfo=UTC`), and `_recorded_by_hour` keys rows by their +01:00 delivery hour, so the recorded day's hourly shape is laid on the fixture's hours of day, as `peaks` lays `_PEAKS`; the docstring says exactly this ("by local hour of delivery").
- RESULT step 6 class: the claim is one harness series over one recorded day; no enumeration rule is named and none is owed for a one-seam harness addition. No actuator write is added (step 16 n/a). No budget, closure, `INERT` or score moved (step 14 n/a).
- RESULT gate scope: `python3 tests/closure.py select --diff <merge base>` prints `MODE: SCOPED -- 0 script(s) run, 38 scoped out.` at this head; the body's 37 was measured against its earlier base 6aee1e5b92, before main added a script. `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- RESULT figure_lint: 3 resolved, 1 not verified (the inline `python3 -c` day-rows command), which this seat re-ran above with the body's output.
- RESULT forward-carry: the body names none, and the PR settles carry 0's item (R11-ADVISOR-BRACKET-DAY) itself; `carry_audit` at the head: 0 finding items.
- RESULT red checks: the owed-reds set (`merge_train.py owed-reds`) does not hold `tests / nightly-status`, the one red check run besides `gate`; it is answered in the body and owes nothing. `gate` has two suites at this head: 143840650287 failure (2026-12-02T22:48Z) and 143876247309 success (2026-12-03T00:12Z); classify holds the older suite's red as pending while runs are busy.
- RESULT CI: `merge_train.py classify cc440faccaffe9f0a324a9c601e70b9e2d53dd1e --pr 4010`, polled at 65 s intervals from 00:22Z; every run 00:22Z..00:52Z printed `WAIT cc440faccaffe9f0a324a9c601e70b9e2d53dd1e pending: gate red: none` (`ev/classify.txt`); the review is otherwise complete, so the verdict returns with `pending-ci: gate` for the relay to post once green.

## Findings

none
