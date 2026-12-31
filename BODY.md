The typing lock follows the stable Home Assistant release through a pull request that a scheduled workflow opens, decision 0011.
The base of this pull request is the first change (the 72 h grace window in `nightly-ha` and the amendment to decision 0011).
Home Assistant itself now waits 24 h after a release on every path; every other package waits 72 h.
Automatic merging is off unless the repository variable `HA_TYPING_AUTOMERGE` is exactly `on`; this pull request does not set it.

The 6 h limit was the only text stating 6, apart from one self-test name. The separate 24 h fallback constant stays.
It now equals the first limit, so the agreement of PyPI, the GitHub release and the image changes no result.
Removing it is more than a deletion: it takes a rename and the removal of `--docker-ver` through the tool, the workflow and the tests.

Trial run, after both changes are on `main`:

1. Actions, "HA typing bump", Run workflow on `main`, `dry_run` ticked, `target_version` blank.
2. `withdraw` succeeds. `prepare` prints `Target Home Assistant version: <version>` and a `status=` line.
3. With `status=up-to-date` (the pin is the stable release) or `status=waiting-pypi`: `check` and `publish` are skipped.
4. With `status=ready`: `prepare` compiles and uploads the lock, `check` reports mypy's exit code, `publish` is skipped.
5. In every case no branch is pushed and no pull request is opened.

A run with `dry_run` unticked, when a newer release exists, is the first that reaches `publish`.
It must open one pull request from `chore/ha-typing-bump` by `hpo-author[bot]`, with no approval and no merge while the variable is unset.

## Approval

This diff amends decision 0011 and, with the first change, adds one line to `CLAUDE.md`.
The owner's approving review at the head is pending; nothing here records it.

## Head

8c190ab5aec59ad13674b3d3d83733f7ac3bcf86

The entity run and the mutant were run at `a4435a998e`. The later merge of `main` changed two roster files only.

## Mutation proof

With `TRIPLE_ORIGIN_HOURS` put back to 6, one check of the `HA typing-lock bumper` section of `tests/entities.py` goes red:
"ha_typing_bump verify-bundle refuses one case per condition, by name, and holds the cooldown at 23h with and without an agreeing image, ...".

## Null control

The same section on this head has no red check. The reviewed line with 6 h is the mutant above: it accepts an agreed release 23 h old.

## Figures

- 3523 entity checks pass: `python3 tests/entities.py`

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
