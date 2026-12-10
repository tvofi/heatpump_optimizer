Fix review: merge d7e88db84b081d6fe2aa29afe8cf1a3f14d8c4d3

bus-nonce: 85cf11697a79fb0f1077f9bd529f7f95
pending-ci: gate

Round: third verdict on #4153, a delta round over the reviewed head 40eb3de48c7a767ae3e8344c9848829a5c6f4852 (packet `## Review scope: delta`). `review_carry.py 40eb3de4 d7e88db8` prints FRESH-REVIEW (`ev/review_carry.txt`): 32eff3ce23 is a hand-resolved merge of origin/main d30c3c1c4c, and d7e88db84b adds no tree change over it.

## Evidence

- RESULT head: I measured d7e88db84b081d6fe2aa29afe8cf1a3f14d8c4d3 in a detached worktree. It is the PR's live head (REST `pulls/4153` `.head.sha`). See `ev/HEAD.txt`.
- RESULT own-diff delta: I diffed the three-dot diff at the previous head against the one at this head (`ev/own_diff_interdiff.txt`). Only three things change. (a) `dev/audit/config/scopes.json` leaves the own diff: the head holds main's copy byte for byte. (b) The `tests/guard_pins.py` one-line topology port (`Buffer tank: 35 L` -> `System water: 35 L`) leaves the own diff: main's #4210 hunk is kept whole. (c) The coordinator hunk header moves by one line. Every other changed line is identical.
- RESULT resolution (a), scopes.json: the D5 `s10` re-cut was redone on main by #4209, which moved `dev/audit/harnesses/**` to `s2`, where this PR had moved `tests/g*`. At the head, `python3 tools/audit/check_scopes.py --repo . --ref HEAD` exits 0, so this PR's intent (s10 within its cap) still holds (`ev/check_scopes.txt`).
- RESULT resolution (b), guard_pins.py: `git diff --numstat d30c3c1c4c <head> -- tests/guard_pins.py` prints `483 0`, so no main line is removed. At the head, `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 602 GUARD PIN CHECKS PASSED`; main d30c3c1c4c prints `ALL 576 GUARD PIN CHECKS PASSED`. The gap of 26 is this PR's pins (`ev/guard_pins_head.txt`, `ev/guard_pins_main.txt`). The body's figure of 602 is re-derived.
- RESULT production: the own diff's `custom_components/` lines are identical to the previously reviewed one-line `_contract_comparison` change (`PRODUCTION-LINES-IDENTICAL`, `ev/untouched.txt`, `ev/production_own_diff.txt`). `www/`, `tests/golden/`, `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched in the own diff. The production lines main brought in (`duty_legs.py`, a coordinator line) are main's own, outside this PR's reviewed code, so the scope is not widened.
- RESULT mutation proof at the merged head (`ev/delta_mutants.txt`). The null control prints `ALL 602 GUARD PIN CHECKS PASSED`.
  - `coordinator.py:9944` `0 < idx` -> `0 <= idx` is KILLED by `8a040c32 the DHW lead index bounds`.
  - `coordinator.py:9984` `0 < idx` -> `0 <= idx` is KILLED by `8a040c32 the room lead index bounds`.
  - The worktree was restored clean after each.
- RESULT vacuous probe (round note) at the head over its merge base prints `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (1 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- RESULT merge: `git merge-tree --write-tree origin/main <head>` against origin/main a70a1db678 exits 0 with no conflict (`ev/merge_tree.txt`). Its LEDGER-MERGE line resolves `tests/closures.json`.
- RESULT D12: the production own diff is unchanged from the previous round, so no axis is newly reached and the prior matrix stands.
- RESULT step 14: the delta moves no budget, golden, claim file or ledger row of this PR's own. Its only own-diff movements are the two removals above, both to main's text.
- RESULT previous verdict's findings: one Note (root-cause-unrecorded: gate) on 40eb3de4's CI deferral. It is CI-run state that does not carry to a new head; this head's runs are read fresh below.
- RESULT CI: this head's runs started after the 04:40Z merge. classify polled from 05:00Z to 05:28Z at 60 s intervals and printed WAIT every time; the last line was `05:27:59 rc=3 WAIT d7e88db84b081d6fe2aa29afe8cf1a3f14d8c4d3 pending: gate red: none ` (`ev/classify_poll.txt`). No required check is red. 1 check run had completed (success) and the rest were queued (`ev/check_runs.txt`, read at 05:14Z). Per the brief, the verdict is returned with `pending-ci: gate`: the relay posts it once gate is green at this head, and refuses it over a red or a moved head.
