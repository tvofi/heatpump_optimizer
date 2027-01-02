A version can now be tried before it is released to everyone. `tools/release/stamp.py --trial` tags `vX.Y.Z-beta.N` on a commit of its own, a child of a green `main`, and pushes the tag alone; `main`, its `VERSION` and the claim files stay as they are, and no later stamp counts the tag. One round gets ten. `release.yml` publishes such a tag as a pre-release, which a home is offered only after switching pre-releases on, and refuses one whose commit changes more than three version lines and the notes. `pages.yml` deploys none. The README says how to opt in and how to go back.

The trial also refuses a notes heading with a trailing blank (the exact heading is now what a regular stamp requires too, as `release.yml` does), reads origin again right before its push and refuses when a regular version at or above its own has landed, and, run without `--push`, prints how to remove the local tag it leaves. Nothing here merges before v12.0.1.

The way back, in the README and in the block the tool adds to a trial's notes, is to restore the backup made before the trial was installed. The Home Assistant Marketplace documentation says, of installing another version: "Do not use this option to return to an earlier version after an update. Restore a backup instead." It also names the switch: "The Pre-release entity is disabled by default. Enable the entity, then turn on the switch", on the repository's device page under Settings > Devices & services > Marketplace. The HACS documentation says its pre-release switch entities are disabled by default and can be enabled in Home Assistant; it gives no entity name and no menu path.

## Head

`63f060c057ae4876c0fb13f4e01d024f8816dac4`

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
- the way-back block put back to the `update.install` steps: "trial: the way back closes the trial's own section" and "trial: the published notes say what is new and how to go back"

## Null control

The unchanged file passes the self-test. A lower regular version landing between the checks and the push does not stop the trial ("trial: a lower regular version landing does not stop it").

## Figures

- An ordinary stamp: `python3 tools/release/stamp.py --self-test` passes on the branch and on main; main's own self-test functions run against the branch's code pass all 297 rows of theirs; the one red is the coverage row, which names `trial_run`'s refusals as unreached because main has no trial rows. main has 298 passing rows and the branch 349, none of main's missing.
- `release.yml`: the three run steps that changed, run from main's text and the branch's for tag `v12.0.1`, on and off main, give the same exit code, output, `gh` arguments and environment.
- The one difference for an ordinary stamp: a `## vX.Y.Z` notes heading with a trailing blank is now refused before anything is written, as `release.yml` already refuses it after the tag.
- The trial and the regular stamp side by side: the self-test row "trial: a real stamp beside it".

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
