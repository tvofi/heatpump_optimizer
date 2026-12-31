Fix review: merge 8c190ab5aec59ad13674b3d3d83733f7ac3bcf86

# review-r13-ha-deps-2-delta (fifth round, the delta alone)

**The decision.** The second pull request can be opened at this head. An unattended merge of a Home Assistant release younger than 24 h is refused on every way I tried, and nothing merges unless the switch is exactly `on`. Nothing blocks. Close N1 and N2 before the switch is turned on.

Reviewed: `fb51262cbe..8c190ab5ae`, that is commit `a4435a998e` and two joins with main. Main is `718a1296a7`, already in the head. The harnesses are mine, in `harness/`, not the fixer's.

## 1. No unattended merge under 24 h

`harness/ways.py` takes the real lock and a synthetic PyPI and GitHub, then runs `verify_bundle`, `verify_automerge` and `land` with the switch `on` and `gate` green. Rows: `harness/ways-head.txt`.

| case | result |
|---|---|
| 25 h, with and without an agreeing image; exactly 24 h | merged (controls) |
| 23.9 h and 7 h, all origins agree | refused |
| 7 h: image unread, image of another release, GitHub 404, GitHub down, source only | refused |
| time stamp absent, null, empty, words, a number, in the future | refused |
| 7 h written in another zone, or with no zone | refused |
| an 80 h file beside one that is 7 h old, yanked, or untimed | refused |
| no files, PyPI 404, PyPI down, no JSON | refused |

Faults put into the code. "Section" is the bumper's part of `tests/entities.py`, run alone: 25 of 25 checks pass at the head.

| fault | section | my cases gone wrong |
|---|---|---|
| first limit back to 6 h | 1 red | 6 |
| fallback limit to 6 h | 2 red | 5 |
| both to 6 h | 2 red | 11 |
| an unknown age counts as old enough | 1 red | 6 |
| one untimed file is overlooked | ends in an error | 0, the tool stops and merges nothing |
| the cooldown condition removed | 1 red | 18 |

Other ways to a merge: Dependabot now ignores `homeassistant`, and its workflow acts only on Dependabot's own pull requests. The merge train needs a reviewer's `merge` verdict at the head. Nothing is armed.

Two inputs pass early and need no change: the age is rounded to 0.001 h, so a merge can come up to 1.8 s early, and a time stamp holding only a date counts from midnight. PyPI's field carries the time of day.
Carry: dismissed: seconds only, and PyPI never sends a bare date

## 2. The switch

`off`, empty, `On`, `ON`, `true`, `True`, `1`, `yes`, `enabled`, and `on` with a space, a line break or quotes: all refused. Only `on` merges. An absent or empty variable reaches the tool as `off` through the workflow's `|| 'off'`. Accepting `On` and `true` in the tool turns the section red.

**N1, note. The workflow's default is not tested.** With `|| 'off'` changed to `|| 'on'` in `ha-typing-bump.yml`, all 25 checks still pass, and an unset variable would then merge. The line is right at this head and the delta does not touch it, so it does not block. But the delta makes decision 0011 promise exactly this. One check that reads the expression in the workflow closes it.
Carry: r13-ha-deps

## 3. `FALLBACK_HA_HOURS`

Honest as it stands. Both limits are 24, `triple_origin` is still computed and reported, and it changes no result. I found no text in the tool, the workflow or decision 0011 that says agreement shortens the wait. "Tiered" in 0011 is still true: 24 h and 72 h. The two limits can be folded into one later.
Carry: r13-ha-deps

## 4. The joins

Both merge commits have the same tree as `git merge-tree` makes from their parents, so nothing was edited by hand. A separate count over CODEOWNERS, `closures.json` and `entities.py` finds no line lost that either side added, and none back that a side had removed. In `closures.json` I also compared the entries of each script: none is missing. The head joins main cleanly; no version, notes, claim or budget file is touched.

## 5. The body

The template's headings are there and the body lint gives 0 errors. The red history was not read here. The mutation proof is true: 6 h turns exactly the named check red. `tests/entities.py` passes all 3523 checks; I ran it at the final head, where the fixer had not.

**N2, note. The trial run does not show what the lead has to see.** A dry run skips `publish`, so it never reads the age, the conditions or the switch. The proof is in the later run with `dry_run` unticked, and the body does not say which line to look for. Suggested text:

> On a run at least 24 h after the release, the `publish` log must hold exactly one `REFUSED:` line: `HA_TYPING_AUTOMERGE is 'off', not 'on'`. Any other `REFUSED:` line is a condition that would also have stopped the merge. A run before 24 h must also say `release-age cooldown not yet satisfied`. `gate` must be seen green on the pull request itself.

`gate` is read only after the conditions, so its state does not show in that log. The approval and the merge call themselves are first used once the switch is on. Step 3 also leaves out `status=skip-unread`, which skips the same jobs.
Carry: r13-ha-deps

**N3, note. "24 h on every path" is too wide.** It holds for the unattended merge. The pull request itself is opened at once, whatever the age, and its generated text does not mention age or cooldown (tried with a release 2 h old). While the switch is off, a seat can review and merge it before 24 h. Either say "every unattended path", or let `print_body` state the time from which the release is old enough.
Carry: r13-ha-deps

## Not done

The workflow was read, not run on GitHub. The variable's present value was not read. `gate` and the mutation table are left to CI.
