Fix review: merge da51cdb5ffded89eaffa4b9f22a5135e2c149029
pending-ci: gate
bus-nonce: 1e529b77a319d2c6744f3bed00af0508

Delta only. 2d615465 was cleared before. After it come 00b4f850, which makes the measurement faster and states the target per round, the bot's closure recording under it (2c2573aa, read by me), and at this head main at e404079a, with batch D1 in it. Against main the pull request changes the same lines as 2c2573aa did against its own base; the one line that falls away is a recorded time in `tests/closures_recorded/tests/features_surface.py.json`. No recorded pin, weight, budget or gate rule moves from 2d615465 to here.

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

## The body

Read again at this head. It names the head and what each commit under it adds, and lists the shortened phrases old and new; they are the ones in the diff.

## Not run by the reviewer

`tests/entities.py`, `tests/structure.py`, `tests/doc_claims.py` and the ratchets at this head; the gate decides. The box ran at 00b4f850, not at this head; the figures are taken on a fixed copy of the source, which the merge does not touch.
