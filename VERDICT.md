Fix review: merge 5e02db0fa7f53ac792b8017ee181992d79453bdf

bus-nonce: 26fad34410c27503ff0a35863949671a

## Round

This is the first round. The review is of the full three-dot diff against merge base 488b1e37c3, which is origin/main at review time. `git diff 488b1e37...origin/main -- dev/governance/roles/` is empty.

## Evidence

- RESULT: diff scope. `tests/mutation_survivors.json` gains 266 lines and loses none. Every added line is `"owner": "debt:D3-s<k>"`: 191 are s3, 62 are s1 and 13 are s2. `grep -cv` against the owner pattern prints 0. The only other change is `dev/programme/delivery/4786.md`. VERSION, the manifest, RELEASE_NOTES and tests/golden are untouched.
- RESULT: owner derivation. A script compares base and head per key (ev/owner-check.txt). Both files have 432 keys. 266 rows are newly owned. Every new owner equals `suggest_owner(anchor, None)`, with 0 mismatches. No other field or key changed. With the live roster, the proposal differs for exactly 20 rows, all `R11-OWNER-TWO-TANK-COUPLING-COP`, which matches the body's figure.
- RESULT: harness at both ends. I ran `mutation_table.py --routing --today 2026-12-20 --live-groups live.json`, with live.json from `live_groups()` at handoff/audit-r11-roster (3 groups). At the base it exits 1: 166 routed, 266 unrouted, 90 past 3 d, and 90 `unrouted since` lines. At the head it exits 0: 432 routed, 0 unrouted. These match the body (ev/routing-base.txt, ev/routing-head.txt).
- RESULT: mutants (ev/mutants.txt). Each of the following makes `--routing` exit 1. M1 deletes one row's owner (1 unrouted past 3 d). M2 swaps a debt:D3-s3 owner for debt:D3-s1 on `away.py`, a module s1 does not cover. M3 sets a bare-ID owner that is no live group. The tree was restored after each.
- RESULT: merge. `git merge-tree --write-tree origin/main 5e02db0f` exits 0 with tree 057bd6c999. origin/main equals the merge base, so main has no newer unrouted rows.
- RESULT: CI. `merge_train.py classify 5e02db0f --pr 4786` prints `GREEN 5e02db0fa7f53ac792b8017ee181992d79453bdf pending: none red: none`. The one failing check-run is `tests / nightly-status`, which is red on main through mutation-ledger-push. It is outside `owed-reds` (tests / mutation, tests / typing, validate / validate-hacs), so no root-cause answer is owed. The ciproxy/4786-5e02db0f RESULT.md shows `VERDICT: PASS` at this head, with `MODE: SCOPED -- 1 script(s) run`, structure, policy_lint and brief_lint all rc=0.
- RESULT: claims. The diff touches no golden fixture or claim file, so env_drift has nothing to move. I did not run it.
- Finder's harness: none is named. The PR fixes main's nightly red, and the lane's own read (`routing_problems` via `--routing`) is the committed harness. I ran it at both ends. The live.json input is my own construction, built from the in-tree `live_groups()`.
- Class: the claim covers every unowned register row. The enumeration is the whole register, and the head prints 0 unrouted, so no seam is left open.
- Figure not re-derived: the 90 `unrouted since` count in job 156076921662's log. I did not fetch the job log. My local base run reproduces 90.
