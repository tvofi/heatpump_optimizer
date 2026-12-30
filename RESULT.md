COMPLETE

# review-r13-ha-deps

- PR 1, `2814d8740e629749312df6f76920f3318829cb2c`: **findings** (one text repair, two notes)
- PR 2, `4ca626ed8f1f8867230c4d1e419010bf3e408f09`: **findings** (four that block, five notes)

Neither may become a pull request as it stands. The design is sound and the repairs are small. Main read: `dfbf802919299ce411797f86236c64797bddbb83`. The switch must stay off until F1 to F4 are repaired.
`ev/HEAD.txt` names PR 2's head, which contains PR 1's. Harness: the reviewer's own, by import of `tools/ci/ha_typing_bump.py` and its entity section; the calls are given with each finding so they can be repeated. No finder's harness exists for this work.

## PR 2: findings that block

**F1. A changed branch can be merged without the conditions being read.** `.github/workflows/ha-typing-bump.yml:333` (arm), `:336` (already-open), `tools/ci/ha_typing_bump.py:636`.
Case: the nine clauses are read once, then auto-merge is armed and left. The live ruleset `main-protect-checks` has `dismiss_stale_reviews_on_push: false` and `require_last_push_approval: false`, so the App's approval stays after a later push. GitHub keeps auto-merge armed when the pusher has write access (its documented behaviour, not tried here). A seat's push to `chore/ha-typing-bump` after arming therefore merges on `gate` alone. `custom_components/` and `tests/typing_budgets.json` have no owner in CODEOWNERS, so code-owner review does not stop those. `--match-head-commit` guards the moment of arming only. Every later run sees `auto_merge` set and answers `already-open` before any check, also with the switch off or the cooldown no longer met: `decide_pr_action({auto_merge: set}, same target, 0, True, False)` and `(..., 0, False, True)` both return `already-open`. So turning the switch off does not disarm.
Smallest repair: do as `tools/audit/seat/selftest_absorb.py:467` does. Do not arm; approve, then merge with `PUT pulls/N/merge` and `sha` = the verified head once `gate` is green there (a later scheduled run, or `workflow_run`, does it). If arming is kept: re-verify an armed pull request on every run, disarm on any refusal or switch off, and accept that the time between runs is open.
Carry: r13-ha-deps

**F2. The bot overwrites a seat's repair.** `tools/ci/ha_typing_bump.py:661,663`, `.github/workflows/ha-typing-bump.yml:370,381`.
Case: the draft body asks a seat or the owner to fix the annotations "on this branch". `prepare` compiles and types main, never the branch, so its mypy result stays red. `decide_pr_action` then returns `update-draft` when the repaired pull request is marked ready, when it conflicts with main, and when the next Home Assistant version appears (all three run). `update-*` resets to main and force-pushes one commit. The lease value is fetched just before the push, so it does not protect the seat's commits.
Smallest repair: before an update, refuse (notice, exit 0) unless the branch is exactly one commit by the App touching the lock alone.
Carry: r13-ha-deps

**F3. When the workflow refuses, no reviewer can be sent either.** `tools/audit/seat/bus.sh:915,969`.
Case: `ha_typing_bump_exempt` reads clauses 1 and 2 only. With the switch off, or on a refusal that itself says "require manual review" (new sdist-only package), the pull request is ready, unapproved, and `bus.sh dispatch` without a given nonce dies with "no second reviewer is dispatched". The pin then waits until the 72 h red. This is the state of the whole rollout period.
Smallest repair: exempt only while the App's approval stands at that head (or auto-merge is armed).
Carry: r13-ha-deps

**F4. mutation-vacuous: most of the clauses can be deleted and the tests stay green.** `tests/entities.py:54385` (number on the trial merge).
Case: the entity section's parts 2 to 4 run against a changed copy of the tool. Control: 3 of 3 checks pass. Killed: draft, mypy. **15 of 17 survive**: the author identity check; the standing-ref and repository check; state open; mergeable False; empty commit list; single commit equals head; stale-hash in verify-automerge; yanked in verify-automerge; stable pin in verify-automerge; budget disagreement in verify-automerge; header changed in verify-bundle; hash problems in verify-bundle; the 24 h fallback lowered to 8 h; HTTP status in the cooldown; CODEOWNERS unreadable. The section's own title says all nine clauses fail closed.
Smallest repair: one refused case per condition, asserting that the refusal's text names that condition.
Carry: r13-ha-deps

## PR 2: notes

**N1. A failed step goes on.** `ha-typing-bump.yml:196` sets `-uo pipefail` without `-e`. The step's tail run with stand-in commands: a refused `git push` with a draft ends 0 and writes a body naming a head that is not on the branch; an empty `ACTION` (the decision crashed) publishes a ready pull request. An unread open-pull-request list counts as "none open" and leads to a push. No merge follows: verify-automerge and `--match-head-commit` still refuse. Repair: `|| die` on the reads, the decision, the commit and the push, and a `case` that refuses an unknown action.
Carry: r13-ha-deps

**N2. Two conditions are read from something other than the head.** `:317`: in `arm-only` the mypy result is that of the lock `prepare` compiled, while the lock checked is the one at the pull request's head. `tools/ci/ha_typing_bump.py:580` compares the commits with the head in the API answer, and nobody compares that with the head whose bytes were read. The `tests / typing` job inside `gate` covers the first, `--match-head-commit` the second. Repair: pass `--head` to verify-automerge, and in `arm-only` require the head's lock to equal the bundle's.
Carry: r13-ha-deps

**N3. The switch is read two ways.** `:278` wants exactly `on`; verify-automerge lowers and strips. `ON` merges a new pull request but never arms a waiting one. Repair: one reading, exact `on`.
Carry: r13-ha-deps

**N4. The bump moves Home Assistant only.** `tools/ci/ha_typing_bump.py:311` overrides every other pin with its old value. For 2026.12.3 to 2026.12.4 the result is byte-identical to the lock main carries. For 2027.1.0b0 (stable check stood in for, since it refuses a beta) only the homeassistant line moves, and hass-nabucasa stays at 2.11.0 below Home Assistant's own 2.11.1. The lock's header says an override holds a pin *past* the required one, so it becomes untrue, and `--no-deps` hides it. A package Home Assistant stops needing also stays for good, and a pin that disappears is not refused: with the zeroconf stanza deleted, verify-bundle and verify-automerge both pass. Repair: list pins below the target's exact requirement, and removed pins, in the report; refuse automatic merge on either.
Carry: r13-ha-deps

**N5. Main's lock can move between check and push.** `:366` resets to a newer main, then the candidate lock is copied over it; the base hash was compared against the older checkout. Repair: compare the hash again after the reset.
Carry: r13-ha-deps

## PR 1: findings

**P1. The decision states two guarantees the tree does not give.** `dev/governance/decisions/0011-app-authored-identity.md:232`. "`hpo-approver` credentials live only in a `main`-restricted environment": `.github/workflows/dependabot-automerge.yml` uses them, and its job names no environment. "Any code-owned path, budget raise or `custom_components/` change is never auto-merged": untrue for class 3 until F1 is repaired. Smallest repair: limit the first sentence to classes 2 and 3; write the second as "at the head the conditions were read at", or land it with F1's repair.
Carry: r13-ha-deps

**P2 (note). The 72 hours start again with every release.** `tests/typing_ruler.py:535` takes the age of the newest release, not the time the pin has been behind: a pin at 2026.9.0 with 2027.1.3 one hour old gives `grace`. Repair: take the age of the oldest stable release newer than the pin.
Carry: r13-ha-deps

**P3 (note). A pin known to be behind is passed when no time can be read.** `tests/typing_ruler.py:530`: 2025.1.0 against 2027.1.3 with nothing readable gives `grace`, a notice and exit 0, every night. Rare, because the version and the image time come from one call. Repair: `::warning::`, as the unread case has.
Carry: r13-ha-deps

PR 1 alone names a workflow that does not exist yet, and Dependabot no longer moves the pin from then on. Merge both on the same day, PR 1 first.

## 1. The conditions

Read by calling the functions with one input changed; the control (all good) returns no refusal.

| condition | true when | unreadable | can a branch or changed file make it true? |
|---|---|---|---|
| 1 author, ref, repository, open, not draft | API answer matches App id, standing ref, main | refused | a fork no; the pull request's author stays the App when someone else pushes, and a commit by another author is accepted |
| 2 the lock alone, one commit | file list and commit list | refused | no at the moment of reading; see F1 for afterwards |
| 3 no owned path | main's CODEOWNERS | refused (file missing); an empty file passes | no, main's copy is read |
| 4 header identical | old lock from main, new from the head | refused | no |
| 5 every pin hashed | the lock's lines | refused | no |
| 6 no new sdist-only package | PyPI, read in publish | refused | no |
| 7 budget agrees, pin at target, mypy 0 | main's budget and tool; mypy from prepare | refused | see N2; `gate` runs mypy again on the head |
| 8 cooldown 6 h, 24 h, 72 h; not yanked | PyPI and the GitHub release, read in publish | no time: refused; no GitHub release: 24 h instead of 6 h | no |
| 9 switch | repository variable | `off` | no |
| `gate` | the ruleset's one required check | stays unmerged | `gate` runs the head's code; the typing job is a required member |

The last real release, live: 2026.12.4 at 47.6 h is `cooldown_ok=True`; the GitHub release could not be read from this box, so the 24 h rule applied.

## 2. The switch, and the dry run

**Off** means: twice a day the workflow still resolves, compiles, mints both App tokens, force-pushes the standing branch and opens or updates the pull request, ready when mypy passes. On a pull request it opens or updates it does not approve or arm; it dismisses the App's earlier approval and disarms. On one already open for the same version it does nothing, so an armed one stays armed (F1).

`dry_run: true` is not the dry run that is needed: it stops after `prepare`, so no condition is read. And while the pin is current (2026.12.4 today) every run ends `status=up-to-date`. Do this at the next stable release, with F1 to F4 repaired:

1. Leave `HA_TYPING_AUTOMERGE` unset. Wait until the release is 24 h old. Turn the schedule's chance out of the way by dispatching before the next 02:17 or 14:17 UTC; a pull request opened too early never shows step 4's line, because the next run says `already-open`.
2. Dispatch on `main` with `dry_run: true`. Must show: `status=ready`; `compiled tests/requirements-typing.txt for homeassistant==X`; "ALL 12 typing-ruler source checks PASSED"; "ALL 9 typing-ruler checks PASSED"; job `publish` skipped. In the artifact: `mypy_rc` is 0, and the lock differs from main only in the homeassistant stanza, or in lines you can explain.
3. Compare the lock with Home Assistant's own requirements (N4).
4. Dispatch on `main` with `dry_run: false`. Must show: `status=ok cooldown_ok=True new_sdist=0`; `ACTION=open-ready OPEN_NUM=none`; then **exactly one** `REFUSED:` line, `HA_TYPING_AUTOMERGE is 'off', not 'on'`. A second `REFUSED:` line is a failed condition. The notice "no hpo-approver token" means the conditions were never read: stop.
5. On the pull request: author `hpo-author[bot]`, one commit, one file, no approval, auto-merge off, `gate` green including `tests / typing`.
6. Only then set the variable to exactly `on` and dispatch again. Must show `ACTION=arm-only` and `OK`; one approval at that head; a merge commit after `gate`. Watch this first one to the end.

## 3. Main

Both merge onto main without a conflict (`git merge-tree`, exit 0; PR 2's includes PR 1). Main is 209 commits ahead of their base and changed three of the same files (CODEOWNERS, closures.json, entities.py).
On the trial merge of both: `typing_ruler.py` 12 of 12; the pinned mypy census in the lock's own environment 9 of 9; `dependabot_merge.py --self-test` 0 failures; `rules_sync.mjs --check` ok; `--stable-ha 2026.12.4 --grace-hours 72` exit 0. `ha_typing_bump.py` has no self-test of its own.
tests/entities.py: PR 2's five new checks pass when run on their own, and PR 1's changed check passes in the suite. Whole suite on the trial merge, full history: all 3503 checks pass, exit 0 (main alone: 3498 of 3498).
`policy_lint.mjs` and `tests/structure.py`: exit 0 on main and on the trial merge. `tests/closures.json` merges through the ledger driver, which asks for the gate that owns the file to run again before a push.
Not run: the workflow itself and the scoped gate.

## 4. Permissions, actions, tokens

- Workflow: `permissions: {}`; both jobs `contents: read`. The workflow's own token only checks out, and is not left in the checkout.
- Actions: all four pinned to a commit, each the same one other workflows here use.
- `prepare` runs uv, pip and mypy without a secret or an environment. `publish` runs main's scripts and installs nothing; it needs `refs/heads/main` and the environment `record-writer`.
- `hpo-author` token: reads the pull request, pushes the branch, opens, edits, marks ready or draft, dismisses reviews. `hpo-approver` token: approves, arms, disarms. Both are made whether or not they are needed, carry the App's whole permission set (not narrowed to this job), are masked, and are revoked on exit.
- Not read: which secrets `record-writer` holds and its branch rule, the variable's value, and the App's permissions (no access from this box; decision 0011 records none for `hpo-approver`).

One point for the owner.
