Fix review: merge 395cbbd55b3d1f4eecd51f29988eeea340a238b2

bus-nonce: c04e1a6ef744cba5a7eaf1a68b27af79
pending-ci: arch-score / arch-score, budget-raise-gate / budget-raise-gate, governance / env-matrix, governance / instrument-self-tests, tests / closure-scope, tests / mutation, tests / nightly-status

## Evidence

- Round 2, a delta round over the reviewed head 262a3d3e7b820dcf59fbd301b08d8be9b510f390. That head was blocked only as `ci-red` because of the inherited `governance / instrument-self-tests` reds, which main fixed in c1a4f2e18e (#4209).
- Delta: 395cbbd55b is a single merge of origin/main 6ece58f66e into 262a3d3e7b. `git show --remerge-diff` is empty, so the merge had no resolution. `review_carry.py 262a3d3e7b 395cbbd55b` prints `CARRY` (`ev/review-carry.txt`). The PR's own three-dot diff is byte-identical before and after: `dev/programme/triage/r11-fold-in.md` (+159) and `dev/programme/delivery/4213.md` (+1). Nothing is under `custom_components/` or `www/`, so the review does not widen and the D12 matrix is not reached.
- The previous verdict's one block (ci-red) is now with CI. At 09:05Z classify reads `WAIT 395cbbd55b... pending: gate red: none` (`ev/classify.log`, `ev/classify-final.txt`). It printed WAIT on every poll from 08:34Z to 09:05Z and never printed RED. Live check-runs at the head (`ev/check-runs.txt`): 5 success, 7 skipped, 0 failure. `governance / instrument-self-tests` is in_progress and `tests / mutation` is queued. The relay posts this verdict only once these are green.
- Round note: `vacuous_probe.py --base 6ece58f66e` gives `PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous-probe.txt`). Step 1 is n/a because the diff has no executable line.
- Null control: re-ran the body's command at the head and it printed `IDENTICAL` (`ev/null-control.txt`). `tests/closure.py select` over the two paths prints `MODE: SCOPED -- 0 script(s) run, 40 scoped out.` (`ev/closure-select.txt`).
- Steps 4, 5 and 14: the diff touches no golden, claim file, budget, `VERSION`, manifest or `RELEASE_NOTES.md`.
- Step 13: `git merge-tree --write-tree origin/main 395cbbd55b` exits 0 (`ev/merge-tree.txt`).
- Step 7: the PR head read by REST is 395cbbd55b3d1f4eecd51f29988eeea340a238b2, which is the SHA the body's `## Head` names. The author is `hpo-author[bot]`.
- Step 11: the body's `## Red checks` reads none. No check is red at this head, so no answer is owed.
- The packet's `head-ready` refusal is this cloud seat's GraphQL 403, not a defect of the head.
- I did not re-check the previous verdict's two figure notes. They were paperwork and the record text has not changed (see Findings).

## Findings

- Note: figure-unverified: this carries over the previous verdict's note on "158 merges" and "roster_queue.py (3)", which re-derived as 160 and 2 under my own reading. The record text is unchanged at this head. Carry: dismissed: a figure in a ruled triage record, paperwork under C5, no later stage reads it as a precondition
