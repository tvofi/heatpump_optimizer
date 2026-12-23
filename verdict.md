Fix review: merge 0279b5fcaf6012156a0341496c060f871e64d582

Round 3 of this review, delta only: 50d311e2 to 8093cbad, plus the previous verdict's findings.

The authored delta is 8093cbad2f1ec075301d4c07fe4e84fe2bdbc4e2. The head 0279b5fc merges it into the pull request branch (parents 91866486 and 8093cbad): git's own merge of the two gives the head's tree, the own diff against main is unchanged, and `review_carry.py 8093cbad 0279b5fc` prints CARRY. It brings in no newer main; the merge base stays 6502411c.

Taken again at 0279b5fc: the tree count and list, the class ratchet with its four controls, both attack harnesses. The mutants and `earned.py` were run at 8093cbad, whose enumerator the head carries unchanged.

## Previous findings

- Finding 1 (mangled `global` store, attribute store, `globals().update(f=...)`, executed text): resolved. The previous harness, unchanged, now misses 1 of 37, and that one is the computed name, stated residue (`ev/attack.txt`). All four shapes are planted in `--returning`.
  Carry: none, repaired in this pull request
- Note on residue: resolved. The docstring names a rebinding from another module and one that never spells the name in this one.
  Carry: none, repaired in this pull request
- Note stale-body: resolved, the body now gives returning 30, star 4 and 32 mutants.
  Carry: none, this pull request's body

## Verified

- Tree 54 at 8093cbad and 0279b5fc, output identical to 50d311e2's. Head merged with main at df870a82 (no conflict): also 54, `tests/class_ratchet.py N-swallowed-failure` rc=0 on each tree.
- `--controls`: null 0, perturb 55, returning 30, star 4, failed=0.
- 24 new executed modules against the new counting rule: 0 misses, against 14 at 50d311e2. Of the 24, four are stated residue and one swaps a function's code object, which is no rebinding (`ev/attack2.txt`, `ev/attack2-prev.txt`).
- The move from 24 to 30 is earned: the old rule drops five of the six new handlers. The sixth, `by_import`, already counted and pins the import form (`ev/earned.txt`).
- Hand-made mutants of the rule: 31 of 32 killed (`ev/mutants.txt`); the survivor is the first note.
- The delta touches two files. `VERSION`, manifest, release notes, claim files, goldens and product code are untouched; the record stays 54.

The attack modules, the mutants and `earned.py` are the reviewer's instruments, not the finder's.

## Not blocking

- Note: weak-pin: reading only the first word of each text field survives all controls. The code reads every word and is right; no planted handler has the name later in a text, such as `exec("import x; by_text = print")`. The lines that count text at all are pinned, so this is no vacuous proof.
  Carry: dismissed: the shipped rule is correct and a regression here needs an edit to that one expression; add the word if the file is touched again
- Note: over-count: a docstring or any string that names a raising helper makes its handlers count again (`ev/earned.txt`). It is the safe direction and the docstring of `mentions` says it, but naming `_fail_update_held` in a string of `coordinator.py` would turn the class red on a harmless edit.
  Carry: dismissed: stated behaviour, and it errs towards counting
- Note: body-head: "Head" also lists 53317933 and 7a77f7d3 as merges of the code head; neither is the head or one of its parents.
  Carry: none, this pull request's body
- The body's 32 mutants are the fixer's own; they were not re-run here.
- pending-ci: gate. The checks of 0279b5fc were queued when read. On 91866486 `gate` was red only because "run(s) [51325620081] at this head are still being judged".

RESULT misses=0 residue=5 cases=24 previous_misses=1 (stated residue) of 37 survivors=1 of 32 count_previous=54 count_head=54 count_merged=54
