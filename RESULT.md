COMPLETE: finish.sh takes --last; with a last pull request `records` takes 29 min 20 s here, not 6

# records-last-pr

`finish.sh` and `NOTES-v12.md` here replace the ones on `probe/pre-t-m4-rehearse`; `objective-logs/` is copied from there unchanged. `handoff-wip/r12-m4-ready` was not moved (still `683dda074a`).

## How to run it (full clone with `gh`, the files of this ref side by side)

    bash finish.sh records --late 5031:<merge or head> --batch 5033:<merge> --last <N>:<merge> --records <R> --push
    bash finish.sh tag     --late 5031:<merge or head> --batch 5033:<merge> --last <N>:<merge> --records <R> --parts speed,readme[,hold]

- Without `--last` it behaves as before (no `--parts`).
- `--parts` keeps the notes' sentences of the parts that came and drops the others. `tag --last` without it is refused; `--parts none` keeps no sentence.
- `--late` may be the head of #5031 when #5031 reaches main inside #5033: the head must be an ancestor of the batch merge, not be in v11.3.5, and be the head GitHub reports for #5031. Its delivery row then names #5033's merge and says so.
- With the README lines on main (`Twenty of the entities below`), `records` takes them out of the records before main comes in: no README in the records, and the records line of the notes no longer says it corrects the README.

## What changes because of one more merge

main then differs from the rehearsed tree, so `records` runs `entities.py`, `doc_claims.py` and the whole objective itself: **29 min 20 s** on this box, against 5 min 33 s without `--last`.

## Sentences for a user (`NOTES-v12.md`, marked `[PART-...]`)

| part | sentence |
|---|---|
| speed | Planning when to heat the hot water up to the hour you need it takes less processor time; the plans are the same. |
| readme | The README now gives the number of entities that ship disabled as twenty, not twenty-one. |
| hold (perhaps) | On a combi store that is one body of water (about equally warm, or tank in tank), a disinfection cycle's charge stays on for the hold time again, as in v11.3.5. |
| the `p2_fact_twice.py` line | none: a development tool |

The pull request's own line is `- [PR-LAST] Last repairs before the release.`

- The speed repair answers a cost that #5033 adds and no release has had: the sentence may be left out (`--parts readme`).
- The hold sentence is written before its repair exists. `probe/pre-t-brc-hygiene-hold` was still INCOMPLETE, leaning to HOLD NOT NEEDED. If a repair comes, check the sentence against it.
- `handoff-wip/r12-last-hold-speed` at `80b0291ce2` carries the README lines identical to the records branch's, and `git merge-tree` of it with `683dda074a` is clean.

## Rehearsal (practice remote in a folder; merges planted: #5033 = `e8abc421c1` on `dfbf802919`, a planted #5034 with the README lines, one line of `dhw_charges.py` and one of `p2_fact_twice.py`, records as #5040; #5031 given by its head)

- `records --last ... --push`: every check passed but `entities.py`, 2 of 3498, both `#1471` window-reader checks that say `no github remote on origin` (the practice remote is a folder), so it did not push. I pushed that commit to the practice remote by hand for `tag`.
- `tag --parts speed,readme` and `--parts none`: the notes hold what was asked, no marked place left; every stamp rule passes but rule 2 (main has no run), claims rule and ledger 0.
- Named and refused, or failed with nothing pushed:

| planted fault | what said it |
|---|---|
| placeholder in the notes | `tag`: marked places left, `RELEASE_NOTES.md:32` |
| placeholder in a record | marked places left, `delivery/5023.md` |
| machine path | 1 added line(s) with a machine path |
| drifted rule file | `rules_sync`, `policy_lint` failed |
| `--last` wrong merge, or wrong number | REFUSE: does not name #N |
| `--last` a merge before the batch | REFUSE: did not merge after #5033 |
| `--late` a commit inside the batch that is not the head | REFUSE: is not the head of #5031 |
| `--late` a commit not on main | REFUSE |
| `--last` left out after it merged | stamp rule 4: #5034 not mentioned |
| unknown `--parts` | usage, rc 2 |

The planted records faults ran with `QUICK=1` (no objective, `entities.py`, `doc_claims.py`). The message label of a `--last` refusal was corrected from `final` to `last` after the long run.

Not proven: #5031's delivery row and GitHub's own marking of #5031 as merged can only be seen after the real merge. The run without `--last` was not repeated here.
