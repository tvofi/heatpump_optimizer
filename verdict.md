Fix review: merge ba78dc5a95bf9591211f8cd32b83b9c65cac2884

pending-ci: gate

Delta review of fbebb2f23b9f..ba78dc5a95bf, on top of this reviewer's signed merge verdict at fbebb2f2 (`probe/rev-4851-a992e1c5`), whose content is carried.

## The delta (`ev/resolution.txt`)

- 6e853928: the bot's commit, 21 added rows under `tests/mutation_ledger/` and nothing else.
- ba78dc5a: a merge of main b91f022a, which now holds #4852. Three files conflict, all of them ledger rows that both sides added. The head takes main's version of each, and equals git's automatic merge in every other file.
- **The pull request's own patch is unchanged.** Its patch-id against main is the same as the reviewed one, efdb8430ac74. So no line of code, test or budget differs from what was reviewed.
- No mutation site is left unpinned by it: main and this head both count as `ev/resolution.txt` says, none added.
- `review_carry.py` answers FRESH-REVIEW because the merge has a hand resolution. This review is that reading.

## Not run

- Any test script at this head, and the full gate. The cloud results named in the verdict at fbebb2f2 are of the tree da7d20be5edd, not of this merge. pending-ci: gate

## Findings

- Note: from the earlier verdicts, landing order: #4842 and #4853 land together and after this one, or the mutation lane goes red on `sensor.py:1411`, which this pull request pins. Carry: #4842
