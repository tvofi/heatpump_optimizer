A version can now be tried before it is released to everyone. `tools/release/stamp.py --trial` tags `vX.Y.Z-beta.N` on a commit of its own, a child of a green `main`, and pushes the tag alone; `main`, its `VERSION` and the claim files stay as they are, and no later stamp counts the tag. One round gets ten. `release.yml` publishes such a tag as a pre-release, which a home is offered only after switching pre-releases on, and refuses one whose commit changes more than three version lines and the notes. `pages.yml` deploys none. The README says how to opt in and how to go back.

The trial also refuses a notes heading with a trailing blank (the exact heading is now what a regular stamp requires too, as `release.yml` does), reads origin again right before its push and refuses when a regular version at or above its own has landed, and, run without `--push`, prints how to remove the local tag it leaves. Nothing here merges before v12.0.1.

Not covered here: the README "To go back" text and the way-back block `trial_notes` writes do not name two cases. A learning file saved by a newer store version is kept and never overwritten, so learning is lost at every restart; a trial that raises `CONFIG_ENTRY_VERSION` does not load after going back. The backup step covers both.

## Head

`636bd5f6d89733390a67c7fd48571eb993b5b008`

## Mutation proof

Each line planted alone in `tools/release/stamp.py`, then `python3 tools/release/stamp.py --self-test`, which fails on the named row:

- push without `--push` (`if True:`): "trial: without --push nothing is pushed"
- push key and host file dropped: "trial: the push carries the key arguments and does not force"
- forced refspec (leading `+`): the same row
- heading compared stripped again: "trial: a heading with a trailing blank"
- second origin check removed: "trial: a regular tag at or above its own lands before the push" and the `VERSION` on `main` row
- that check made `>`, or blind to tags: the tag row
- that check blind to `origin/main`'s `VERSION`: the `VERSION` on `main` row
- removal message dropped: "trial: without --push the run says how to remove its local tag"

## Null control

The unchanged file passes the self-test. A lower regular version landing between the checks and the push does not stop the trial ("trial: a lower regular version landing does not stop it").

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
