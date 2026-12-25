Fix review: merge 2c2573aae300af1034f8486210f57f7fe40d44b0
pending-ci: gate

Delta only. 2d615465 was cleared before; what follows it is 00b4f85047b6733d99947789b49ff6c120d43c80, which makes the measurement faster and states the target per round. This head is that commit on top of the bot's closure recording 1b91c02c. The two trees differ in `tests/closures.json`, which gains the eight new planted scripts for two readers, and in ten recorded times; in nothing else. No recorded pin, weight, budget or gate rule moves from 2d615465 to here.

`expected.json` and `tests/arch_score.py` are code-owned and need tvofi's approving review.

## The figures do not move

The box at 00b4f850 (`ciproxy/4921-00b4f850-equal-time`) dumped the live vectors and the whole tree's measurement before and after the change. The reviewer unpacked both dumps and compared them: byte for byte the same.

`tests/arch_score.py`, the live calibration included, passes there: 602 of 602 at 2d615465 and 603 of 603 at 00b4f850. The four checks that were red at c93f434d are green, and no pin was moved for it. Under coverage the script took 2341 s before and 1869 s after, one run each on one box.

## The three changes in the code

- The flat walk replaces `ast.walk` for the measurement. A new check holds it to the standard walk, node by node and in order, over every module of the integration. Read by the reviewer over 138 modules: the same.
- The base classes of a class are remembered on the parsed package. The class table is complete when the package is built, and each caller gets a copy of the list. Read over 476 classes: the same.
- The scan for copies inside one function is left out of the score's rows. No score value reads it; the equal vectors show it.

## The target

22.7 over 17 metrics in round 12 and 22.2 over 16 from round 13, in decision 0015, the planner's contract and the score's guide. The three agree, and so do the figures: log2(1/0.7) times 44.18 and times 43.19.

The planner's contract shortens some phrases to make room. Read one by one: no condition is dropped. "Admissible" loses "end to end" and keeps "across the round, not only per pull request".

## Before this is signed

- Note: the pull request still names 2d615465 as its head. The body must name this head, what 00b4f850 adds, and the shortened phrases old and new. Carry: dismissed: the reviewer reads the body again before signing

## Not run by the reviewer

`tests/entities.py`, `tests/structure.py`, `tests/doc_claims.py` and the ratchets at this head; the gate decides. The box ran at 00b4f850, not at this head; none of the differing files is a figure.
