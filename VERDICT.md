Fix review: merge cd6070c4ce02e7e234b7627efc12f6b3065020ad

bus-nonce: 8f98114607f7251a2c660e1f0e3b8c22

Round: a later round over the reviewed head 05d9e947c8c46e4a671c883d3cefca6bd50dcf9c, with a delta scope. The delta is one merge commit (cd6070c4ce) that brings in origin/main at 9b2f673209: #4118, #4157 and #4182. The previous verdict was `merge` and had no findings, so no finding needs resolving. The delta's production line (custom_components/heatpump_optimizer/services.py) is main's own #4118 and does not reach snapshots.py or the branch's checks, so the review is not widened. The branch's own three-dot diff (merge base 9b2f673209) is tests/features_surface.py, eight mutation-ledger files and dev/programme/delivery/4143.md. It has no `custom_components/`, `www/`, VERSION, manifest, RELEASE_NOTES or golden path. So no kernel sweep, D12 matrix or widened review is owed (D12 matrix: n/a, no production line moves).

## Evidence

- RESULT head: PR #4143's head, read over REST before and after the review, is cd6070c4ce02e7e234b7627efc12f6b3065020ad (`ev/HEAD.txt`).
- RESULT ci: `merge_train.py classify cd6070c4ce02e7e234b7627efc12f6b3065020ad --pr 4143` returned rc=0: `GREEN cd6070c4ce02e7e234b7627efc12f6b3065020ad pending: none red: none` (`ev/classify.txt`). No red, so no `## Red checks` answer is owed.
- RESULT merge: `git merge-tree --write-tree origin/main cd6070c4ce02e7e234b7627efc12f6b3065020ad` returned rc=0 with no conflict. origin/main is 9b2f673209, which is the merge base (`ev/merge-tree.txt`).
- RESULT delta: the branch's own added lines in tests/features_surface.py are identical at 05d9e947c8 (three-dot from 004cfc9296) and at this head (three-dot from 9b2f673209). Its ledger and delivery-row diffs are byte-identical between the two. snapshots.py does not change between the two merge bases.
- RESULT mutation proof re-run at this head: I applied each of the five spec mutants to a `git archive` copy of the head and ran tests/features_surface.py with PYTHONPATH=tests/hastub. Each mutant fails exactly 1 of 575 checks, and that check is the one written for it: CONST 16 `[taken 16, loaded 16]`; observe_bias CMP_BOUND >= `[edge alarmed=True days=7]`; best_restore BOOLOP or; best_restore CMP_BOUND >; best_restore GUARD_OFF `[malformed warned []]`. The NULL run is `ALL 575 FEATURE CHECKS (surface) PASSED` at rc=0 (`ev/mutants.txt`, `ev/null-summary.txt`, `ev/null-full.txt`, driver `ev/mut.sh.txt`). Each mutant fails only a check this branch adds, so main's newly merged checks kill none of them. The pins are therefore still earned (step 14), and no pinned test passes once the fix is reverted.
- RESULT cheap checks at the head (`ev/cheap-checks.txt`):
  - vacuous probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`
  - `FEATURES FREEZE: HOLDS (0 refusal(s))`
  - `mutation_table.py --normalize`: 0 retired keys
  - unpinned snapshots.py sites: 0 for every kind (BOOLOP, CMP_BOUND, CONST, GUARD_OFF, RETURN_DEL, CLAMP_DROP, RAISE_DEL)
  - `STRUCTURE RATCHET PASSED`
  - `closure.py select`: `MODE: SCOPED -- 3 script(s) run, 37 scoped out`. This is after I removed the stray directory described under Friction. With it present, the first run printed `MODE: FULL`.
- RESULT packet: review_packet.py refused `head-ready` because its live-head read goes over GraphQL (HTTP 403 in this seat). The head and the checks were read again over REST and through classify, as above.

## Findings

none

## Friction

- tools/audit/seat/review_packet.py `unread_state()` again wrote `<repo>/.git\n/hpo-unread.json`, a directory with a newline in its name, in the clone root. That turned `tests/closure.py select` into `MODE: FULL` until I removed it. The previous round reported the same thing. The fix is a `.strip()` on the `git rev-parse` output. Its live-head read also uses GraphQL, which this seat refuses. Both are handed to the instrument's owner; a reviewer seat does not act on them.
