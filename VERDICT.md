Fix review: merge 05d9e947c8c46e4a671c883d3cefca6bd50dcf9c

bus-nonce: 1f230708c5aafc92cf9d9a3882011c6c

Round: a later round over the reviewed head b5128c7290647d642d044dc26d8c5bd0954e53b2, with a delta scope. The delta is three merge commits that bring in origin/main (08a5a50ac1, 6d9e65063b, 05d9e947c8). The previous verdict was `merge` and had no findings, so no finding needs resolving. The branch's own three-dot diff (merge base 004cfc9296) is tests/features_surface.py, the mutation ledger and dev/programme/delivery/4143.md, with no `custom_components/`, `www/`, VERSION, manifest, RELEASE_NOTES or golden path. So no kernel sweep, D12 matrix or widened review is owed (D12 matrix: n/a, no production line moves).

## Evidence

- RESULT head: PR #4143's head, read back over REST before and after the review, is 05d9e947c8c46e4a671c883d3cefca6bd50dcf9c (`ev/HEAD.txt`).
- RESULT ci: `merge_train.py classify 05d9e947c8c46e4a671c883d3cefca6bd50dcf9c --pr 4143` returned rc=0 twice: `GREEN 05d9e947c8c46e4a671c883d3cefca6bd50dcf9c pending: none red: none` (`ev/classify.txt`). No red, so no `## Red checks` answer is owed.
- RESULT merge: `git merge-tree --write-tree origin/main 05d9e947c8c46e4a671c883d3cefca6bd50dcf9c` returned rc=0 with no conflict (`ev/merge-tree.txt`).
- RESULT delta: the branch's own tests/features_surface.py hunk is the same at b5128c7290 (three-dot from c6e70c0b9c) and at this head (three-dot from 004cfc9296), apart from one blank line added during merge resolution. The from_dict GUARD_OFF ledger file dropped out of the three-dot set because main already carries it, byte-identical. snapshots.py does not change between the two merge bases. Main's own +504 lines in features_surface.py arrive through the merge and are not this PR's delta.
- RESULT mutation proof re-run at this head after the merge: I applied each of the five spec mutants to a `git archive` copy of the head and ran tests/features_surface.py with PYTHONPATH=tests/hastub. Each mutant fails exactly 1 of 548 checks, and that check is the one written for it: CONST 16 `[taken 16, loaded 16]`; observe_bias CMP_BOUND >= `[edge alarmed=True]`; best_restore BOOLOP or; best_restore CMP_BOUND >; best_restore GUARD_OFF `[malformed warned []]`. The NULL run passes all 548 at rc=0; its logged OSError traceback is an expected store-failure check (`ev/mutants.txt`, `ev/null-full.txt`, driver `ev/mut.sh.txt`). Because each mutant fails only a check this branch adds, main's merged-in checks kill none of them. The pins are therefore still earned (step 14), and no pinned test passes once the fix is reverted.
- RESULT cheap checks at the head (`ev/cheap-checks.txt`):
  - vacuous probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`
  - `FEATURES FREEZE: HOLDS (0 refusal(s))`
  - `mutation_table.py --normalize`: 0 retired keys
  - unpinned snapshots.py sites: 0 for every kind (BOOLOP, CMP_BOUND, CONST, GUARD_OFF, RETURN_DEL, CLAMP_DROP, RAISE_DEL)
  - `STRUCTURE RATCHET PASSED`
  - `closure.py select`: `MODE: SCOPED -- 3 script(s) run, 37 scoped out`
  - tests/entities.py was stopped after about 8 minutes with no output; the green CI gate at this head covers it.

## Findings

none

## Friction

- tools/audit/seat/review_packet.py:326 `unread_state()` builds its path from un-stripped `git rev-parse` stdout. It therefore wrote `<repo>/.git\n/hpo-unread.json`, a newline-named directory in the clone root and not in the git directory. That untracked directory turned `tests/closure.py select` from SCOPED to `MODE: FULL` until I removed it. The fix is a `.strip()` on that call. I am handing this to the instrument's owner, not acting on it from a reviewer seat.
