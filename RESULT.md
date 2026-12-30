COMPLETE

Fix review: blocked bcf4edc21f71b8455b3769f7038d8eddad33936c gate-red: tests/doc_claims.py, one docstring sentence over 40 words
Fix review: blocked d1e272d0477df0809bd6b8be008d573ffe732f5b class-open: lock content no condition reads (hashes of unchanged pins, late files, option lines)

# review-r13-ha-deps-2 (second round)

**The decision.** Neither may be opened as it stands, and every repair is small. PR 1 needs one sentence split (P4), after which I have nothing against it. PR 2 needs F1, F2, F4 and F5 before it merges, and F3 before the switch goes on. With `HA_TYPING_AUTOMERGE` never set, none of F1 to F3 can reach main without a reviewer, because no approval is ever given. With it `on`, F1 can reach main with nobody looking, and F3 leaves an approval that does not belong to the head.

Main is `dfbf802919`. The first review's findings are all cured at these heads, except that F1's and F4's repairs leave the remainders in F3 and F4 below. The harnesses are mine (`harness/`); the first review committed none, so its cases were rebuilt from its text.

## Findings on PR 2, worst first

**F1 (blocks). Files can enter the lock that no condition looks at.** `tools/ci/ha_typing_bump.py:460-464` (what counts as changed), `:248-253` (age), `:152-167` (hashes).
- A pin counts as changed only when its version changes. The compile step takes every hash PyPI lists on that day. Run for real with uv 0.14.0 on this lock: with 1 of aiohttp 3.14.5's 161 hashes in the old lock, the new lock has all 161. `verify-bundle` then gives rc 0, `changed` names homeassistant alone, and the cooldown is met.
- So a file somebody uploads yesterday to an old, already pinned release goes to main with no cooldown and no mention in the pull request. pip prefers a wheel with a higher build number, so such a file is the one installed, in CI and in the seats' environments. This needs control of one PyPI project, and nothing in this repository.
- The same gap in a release that did change: its age is that of its oldest file. A file 6 minutes old beside one 80 h old gives `cooldown_ok=True`.
- No hash is compared with PyPI's own digest: a lock with every hash replaced passes all conditions. pip would refuse that one, so this matters only together with F2.
Smallest repair: in `verify_bundle`, refuse a pin whose version is unchanged and whose hashes differ from main's; take the newest upload time; require a changed pin's hashes to equal the digests PyPI lists. Better still, let the compile step keep main's lines for unchanged pins, so that a new wheel elsewhere does not stop every bump.
Carry: r13-ha-deps

**F2 (blocks, same repair place). An option line can hide behind a comment.** `tools/ci/ha_typing_bump.py:154`.
Case: the lock's body ends with `# note \` and then `--extra-index-url https://evil.invalid/simple`. The check joins lines at a backslash before it drops comments, so it sees one comment. pip 26.3.1 does not continue a comment, and reads the second line as an extra index (run). `verify-bundle` gives rc 0 and there is no refusal; the same line without the comment is refused (control). It needs a `prepare` job that has been taken over. That is the case `publish` is there for, and `prepare` installs the new versions, building any sdist, before a cooldown is read.
Smallest repair: require the lock to equal its header, a blank line and `parse_stanzas`' own output, so that the body can hold pins and hashes only.
Carry: r13-ha-deps

**F3 (blocks switching on). The approval stands without its conditions.** `tools/ci/ha_typing_bump.py:781-798`, `.github/workflows/ha-typing-bump.yml:225-229`.
This is the one the builder names. While the switch is off and always has been: no hole, since no approval exists. When it is on: yes, a hole for anyone who can push to this repository.
- `land` approves before it reads `gate`, so on a new pull request the approval always waits for the next run, about 12 h. The ruleset does not dismiss it on a push and asks for one approval and `gate`. A second commit pushed in that time therefore meets both, and a person or seat can merge it by hand unless a file in it has a code owner. The workflow itself never merges such a head (S1, S2 in `harness/state.py`), and `merge_pr.sh` refuses it for want of a verdict.
- The run that should dismiss it often does not get that far. A yanked release gives `waiting-pypi` and `publish` is skipped. An unread or rolled-back stable tag, a failed compile or install, a moved main lock, a refused bundle and a failed push all end before `land`. So do these when the switch has just been turned off. The header's sentence "any refusal dismisses the App's approval" is not true.
- A 405 or 409 at the merge also leaves it standing.
Smallest repair: in `land`, read `gate` first, approve only when it is green, and dismiss again when the merge does not answer 200. The approval then lives for seconds. `bus.sh`'s exemption follows the approval, so a waiting pull request could then be sent a reviewer: harmless, but say so.
Carry: r13-ha-deps

**F4 (blocks, tests). mutation-vacuous: three survivors.** `tests/entities.py`, the HA section. I ran 57 deletions and changes; 14 of the first review's 15 survivors now fail a test; the line of the fifteenth is gone, since a release that cannot be read has no age and is refused (tested). Five of mine survive. Two change nothing that can happen (a non-200 answer never carries data; a release with every file yanked is unavailable anyway). Three are real:
- `if old_meta["http_status"] != 200 or old_meta["has_wheel"]` (`:501`) made never true: a package that had a wheel and now has only a source build is no longer refused;
- the same line without its first half: an unread old release passes;
- `available` (`:256`) without `has_py314`: a release with no file for this Python is `ready`.
Smallest repair: one case for each.
Carry: r13-ha-deps

**F5 (blocks, `gate` would be red). The closures check fails on the joined tree.** `tools/ci/ha_typing_bump.py:77`, `tests/closure.py:384,697`.
The tool loads `tools/pr/dependabot_merge.py`. `tests/closure.py` calls everything in `tools/pr/` unread unless it is named as an exception, and this file is not. `closure.py check` over a fresh recording of every script: rc 1, "INERT READS UNDER-APPROXIMATED", `tests/entities.py`. The automatic repair job cannot fix this one, because its merge refuses a file that is both.
Smallest repair, tried: name the file in `INERT_EXCEPT`, and add it to the closures of `tests/entities.py` and `tests/class_ratchet.py`. The check then gives rc 0.
Carry: r13-ha-deps

**N1 (note, repair before switching on). Both tokens hold more than the path needs.** `ha-typing-bump.yml:246,252`, `tools/pr/app_mint.sh`. See part 3.
Carry: r13-ha-deps

**N2 (note). Closing the pull request does not stop it.** With no open pull request, `decide_pr_action` answers `open-ready`, so the next run opens a new one, and with the switch on that one merges. Only the switch stops it. Smallest repair: say so in the pull request's body.
Carry: r13-ha-deps

**N3 (note). A merge that GitHub always refuses is silent.** 405 and 409 end with rc 0 and "pending" on every run. If a rule can never be met, nothing is red until the 72 h age check. The ruleset has `require_extra_approval_for_unattributed_changes: true`, which this path has never met. Smallest repair: `::warning::` when `gate` was green and the merge was refused.
Carry: r13-ha-deps

## Finding on PR 1

**P4 (blocks, `gate` would be red). One sentence is too long for the comment ratchet.** `tests/typing_ruler.py`, docstring of `stable_pin_status`, "When ``grace_hours > 0`` and ``have < latest``, the age is that ...".
`tests/doc_claims.py` on the joined tree: 1 of 494 checks fails, long units 8 to 9 in this file. Main alone passes that check, and main with PR 1 alone fails it. It came with the P2 repair; PR 2 contains it too.
Smallest repair, tried: end the sentence after "unreadable)" and begin the next with "An age". The check then passes.
Carry: r13-ha-deps

Not a finding: from PR 1's merge until PR 2's, Dependabot no longer moves the homeassistant pin and nothing else does; a seat must, or the nightly goes red 72 h after the next release.

## 1. The first review's findings, before and after

Before is `8d15621ee5` (PR 2) and `2814d8740e` (PR 1). After is the two heads.

| finding | before | after | cured |
|---|---|---|---|
| F1 armed and left | armed, switch off: `already-open` | `land`; a moved head gets 409, nothing is armed | yes; the approval remains, F3 |
| F2 seat's commit | pushed over | not pushed | yes |
| F3 no reviewer | exempt for approved, none, dismissed, older head, other user: all five | the approved one alone | yes |
| F4 vacuous tests | 15 of 17 survive (its count) | 14 fail a test, one line is gone | yes; three others, F4 |
| N1 failed step | an empty action pushes | stops, nothing pushed | yes |
| N2 not the head's | no comparison | another head and an unchecked lock are both refused | yes |
| N3 switch | `ON` and ` on` pass | both refused | yes |
| N4 pins | removed and below: pass | both refused, by name | yes |
| N5 main moves | pushed over a moved lock | not pushed | yes |
| P1 two sentences | too wide | both limited to what the tree does (read) | yes |
| P2 window restarts | 2000 h behind, newest release 1 h old: `grace` | `behind`; 1 h behind stays `grace` | yes |
| P3 no time readable | `grace` | `unread`, a warning | yes |

F2, N1 and N5 were run with the publish step itself against stand-in commands, with PR 2's own test bench; the other rows with my own calls.

## 2. From a new release to main

| attack | result |
|---|---|
| head moves between approval and merge | merge is bound to the sha: 409, not merged; approval left (F3) |
| second commit on the branch | refused: more than one commit, or another head |
| second file, renamed file | refused: the file list must be the lock alone, modified |
| another check named `gate` | must be GitHub Actions, this head, the newest; the ruleset also asks for `gate` from Actions. Only `ci.yml` has a job of that name |
| `gate` run again and red | newest counts: not merged |
| run fails before `land` | nothing merges; approval left (F3) |
| release yanked | not merged; approval left (F3) |
| file added to a pinned release | **passes**, F1 |
| older version given by hand | `up-to-date`, nothing done |
| main's lock changes while the pull request waits | the lock is compiled again from main's and must equal the head's: refused |
| the merging App going round the ruleset | no: the bypass list holds deploy keys and `hpo-ledger`, not `hpo-author` |

So, by the workflow's own hand, only the lock file reaches main, by the App, with `gate` green at that head. What may be inside that lock file is the open part (F1, F2).

## 3. Rights

The workflow's own token is least: nothing at the top, `contents: read` in both jobs, `checks: read` added in `publish` for `gate`. `prepare` has no secret.

The App tokens are not. `app_mint.sh` asks for no narrowing, so each carries its App's whole grant. For `hpo-author` that is contents, pull requests **and workflows**, read and write (decision 0011). This path needs contents and pull requests. It could also change workflow files on any branch but main, push over any seat's branch, edit or close any pull request, and merge any that is approved and green. `hpo-approver` needs pull requests alone; its grant is not on record, and could not be read from here. With both tokens in one step, that step could approve and merge any pull request without a code owner.
Repair: a permissions argument for `mint_token`; `nightly.yml:1048-1078` already asks for exactly such narrowed tokens for the same two Apps. Mint the approver's only when it is about to approve.

## 4. Joined with main `dfbf802919`

Both join without a conflict (`git merge-tree` rc 0 for each; `tests/closures.json` through its ledger driver). PR 2's joined tree, `e560d59fff`, holds PR 1 too.

| check | PR 2 (and 1) + main | PR 1 + main |
|---|---|---|
| `tests/entities.py` | rc 0, all 3512 checks pass | not run alone |
| `tests/typing_ruler.py` | rc 0, 12 of 12 | rc 0 |
| `tests/structure.py` | rc 0 | rc 0 |
| `policy_lint.mjs` | rc 0, 0 errors | rc 0 |
| `rules_sync.mjs --check`, `dependabot_merge.py --self-test` | not run | rc 0, 0 failures |
| closures: every script recorded anew (`derive_closures.sh --record-only`, rc 0), then `closure.py check` | **rc 1**, F5; `doc_claims.py` rc 1 while recorded, P4; every other script rc 0 | not run alone |

Neither head touches `VERSION`, the notes, a claim file, a golden, a budget or `custom_components/`.

## 5. What a dry run must show before the switch goes on

`dry_run: true` stops before any condition is read, and a run without a new release ends `up-to-date`. So: at the next stable release, all findings repaired, switch unset.
1. `dry_run: true` on `main`: `status=ready`, `mypy` rc 0, `publish` skipped.
2. The lock in its artifact differs from main's in homeassistant's lines alone; any other changed hash is explained.
3. `dry_run: false`: `ACTION=open-ready`, `status=ok cooldown_ok=True new_sdist=0`, then exactly one `REFUSED:` line, the switch.
4. The pull request: author `hpo-author[bot]`, one commit, one file, no approval, nothing armed, `gate` green with `tests / typing` run and not skipped.
5. A second run says `ACTION=land`, and again that one `REFUSED:` line.
6. A seat's commit on the branch: the next run reports the changed file list or leaves the branch as it is, and pushes nothing over it.
7. The log's token rights: author contents and pull requests, approver pull requests, nothing else.
8. Then the switch, exactly `on`, with someone watching: approval and merge at that same sha (a 405 here is N3), and no approval left if it did not merge.

## Not read or not run

The workflow itself, the scoped gate, the Apps' live permissions, the environment's rules and secrets, the variable's value. No red history was read. How GitHub treats a stale approval is read from the ruleset's settings, not tried.
