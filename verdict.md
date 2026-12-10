Fix review: merge c0e5aa428a873a5c3afc43f7987239bd734c16db

bus-nonce: 64dde44bb7406f2aba2d9208990f0d4a
pending-ci: gate

## Review scope

This is a later round over the reviewed head 88e8d1c68d9c5a8356f05e98c8becc7960b81d5e, with scope `delta`. The delta is one merge commit, c0e5aa428, which merges origin/main 6ece58f66e into 88e8d1c68 with no authored commit. `review_carry.py 88e8d1c6 c0e5aa42` prints `FRESH-REVIEW`, because the own-diff range moved: 44bcd608..88e8d1c6 became 6ece58f6..c0e5aa42. `git show --remerge-diff c0e5aa428` prints no content hunk. The only event is the ledger driver's `LEDGER-MERGE: resolved tests/closures.json` (closures.tests/entities.py merged as a set, 639 entries). The PR's own diff touches nothing under `custom_components/**` or `www/**`, so the review is not widened. No D12 matrix is owed, and no kernel run applies.

## Findings

- Residual: none. The previous verdict at 88e8d1c6 was `merge`. Its one note (main-red `governance / instrument-self-tests`, Carry #4209) is settled by this delta: #4209 is merged into main as d30c3c1c4c, and that merge is part of 6ece58f66e, the merge base of this head. Carry: dismissed: nothing left to hand on

## Evidence

- RESULT own diff unchanged: there are 74 files in both own diffs. Each file's +/- lines are identical between `git diff 44bcd608 88e8d1c6` and `git diff 6ece58f6 c0e5aa42`, and the whole-diff +/- compare exits rc 0 (`ev/own-diff-compare.txt`, `ev/own-diff-old.patch`, `ev/own-diff-new.patch`, `ev/remerge-diff.txt`).
- RESULT register vs main 6ece58f6: the head and main have the same key set, 238 rows each. 238 rows differ only in `owner`, and 0 rows differ in any other field. Main's owner set is {None}. 0 head owners differ from `mutation_table.suggest_owner(anchor, None)` (`ev/register-vs-main.txt`).
- RESULT routing, measured with `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --routing --today 2026-12-10`:
  - At the head it prints `238 open, 238 routed, 0 unrouted (0 past 3 d), 66 gap, 0 gap unowned, 0 gap past due`, rc 0 (`ev/routing-head.txt`).
  - Null control: the same command with main's `tests/mutation_survivors.json` swapped in prints `238 open, 0 routed, 238 unrouted (238 past 3 d)`, rc 1 (`ev/routing-nullctl-mainrows.txt`).
- RESULT mutation proof: the delta adds no line. The prior reviewer's 31 hand mutants (31 KILLED, null SURVIVED) carry. `vacuous_probe.py --head c0e5aa42 --base 6ece58f6` prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous.txt`).
- RESULT merge: `git merge-tree --write-tree origin/main c0e5aa42` exits rc 0, with origin/main at 6ece58f6 (`ev/merge-tree.txt`).
- RESULT untouched: the own diff changes no VERSION, manifest, RELEASE_NOTES, golden fixture, claim file or `*_budgets.json`.
- RESULT role contract: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- RESULT body: `## Head` names c0e5aa428a873a5c3afc43f7987239bd734c16db, the head read over REST.
- RESULT packet: `review_packet.py` refused `head-ready` only because classify was unreadable over GraphQL (403). merge_train classify reads the head over REST.
- RESULT CI: from 08:38Z to 09:08Z, `merge_train.py classify c0e5aa42 --pr 4130` printed `WAIT c0e5aa428a873a5c3afc43f7987239bd734c16db pending: gate red: none` (rc 3) on every run, at least 60 s apart (`ev/classify.txt`). The check-runs API shows only `prelude` and `cancel-superseded`, both still queued, so this verdict carries `pending-ci: gate`. The owed-reds set is `tests / coverage-ratchet`, `tests / fast (3.14)`, `tests / mutation`, `tests / typing` and `validate / validate-hacs`.
