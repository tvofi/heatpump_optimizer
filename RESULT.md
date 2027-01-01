Fix done: 636bd5f6d89733390a67c7fd48571eb993b5b008

Branch handoff-wip/r13-beta-channel, one commit on 00578b1271 (fast-forward). Body: handoff-body/r13-beta-channel (08e9f8b7f8e3).
Only tools/release/stamp.py changed.

Blocking: push_always, push_nokey, push_force each planted alone fail the self-test; the unchanged file passes.
Note 1: notes_section now wants the exact heading, so a trailing blank is refused before the tag (regular stamp too).
Note 2: trial_run fetches again before its push and refuses when a regular tag or origin/main VERSION is at or above X.Y.Z.
Note 3: without --push the local tag is kept and the run prints the git tag -d command.
Each note's rows fail when its line is broken (heading, origin check removed, made >, tag half, VERSION half, message).

Run at the head: stamp.py --self-test pass; tests/structure.py pass; scoped gate (GATE_SCOPE=auto) 10 scripts passed,
37 scoped out. policy_lint --pr-body 0 errors; red history not read in this box.

Not done: review note 4's Docs line (README "To go back" and trial_notes naming the two cases) was outside the three
notes. The body states it; Forward-carry reads none because no tracked file holds the R13-BETA-CHANNEL brief.
Not merged from main: the branch's merge base stays 4989674191b5.
Nothing merges before v12.0.1; the lead opens the pull request.
