Fix review: merge f75693c164aff7ef4fc01c9db6169f8f286d1551
pending-ci: gate
unsigned: no bus nonce yet

Delta only, 08c38718 to this head, one commit. da51cdb5 was signed before; the signature did not carry to 08c38718, because the bot's closure recording showed that the new check `flat_walk` read every module of today's integration.

Merge, on two conditions, both read before the merge and neither needed before the push:

1. the box `ciproxy-4921-f75693c1-rec`: `tests/arch_score.py` whole, rc 0;
2. `tests/closure.py check` green at this head, with no integration module back in the closure of `tests/arch_score.py`.

## What was read

- `flat_walk` now reads the package of the calibration's pinned tree, through `cases.extract_pin`, as the other checks of the script do. It refuses an empty package. A change to the integration can no longer move its result.
- `tests/closures.json` is byte for byte what it was at da51cdb5: the 139 added lines are out again.
- Against da51cdb5 the head differs in that one function and in three recorded times.
- The check loses nothing it is there for: that the flat walk gives the nodes of `ast.walk` in its order is a property of the walk, and the reviewer has also read it over the 138 modules of today's integration: the same.

## The run time

The box `ciproxy/4921-da51-arch` (af57d5d0) ran both forms on one tree: 2074 s in the pull request's form, 1943 s in the form main's push uses, both rc 0. The limit is 60 minutes. That is a cloud box's time; GitHub's own time is not known until its run ends.

## The body

It has to name this head, say why the 139 lines went out again, and list the two runs of da51cdb5 that GitHub cancelled at their time limits. Not a condition of the push; `pr-contract` and the reviewer read it at the signature.

## Not run by the reviewer

`tests/arch_score.py` whole. The author's own run was stopped at 326 checks, none red.
