Design review: revise 1e94f8dacc7a22fa4bd5a1ea9a74fde42fad1972 architecture-unsound

- Design review: revise step 1 (1e94f8dacc7a22fa4bd5a1ea9a74fde42fad1972)
- Design review: approve 1e94f8dacc7a22fa4bd5a1ea9a74fde42fad1972 step 2
- Design review: approve 1e94f8dacc7a22fa4bd5a1ea9a74fde42fad1972 step 3
- Design review: revise step 4 (1e94f8dacc7a22fa4bd5a1ea9a74fde42fad1972)

Groups R13-GATE-writer-reviewer, R13-GATE-one-door, R13-GATE-test-box. Third note, so by `design-review.md` step 1 is cut again to the smallest shape (proposed below), not argued a fourth time. `D:` is a line of DESIGN.md. main is still at the note's base, dfbf802919.

**How this was read.** A routing hook in this box refused me direct reads after a few calls. I judged DESIGN.md, the two models and the cited code from line-numbered extracts made by helper agents, not from the files themselves. What I ran myself: the models, the spikes, the three programs in `harness/`, the reflog trial, and the live rules on main. Not run: `wait.py`, `standin_cost.py`, `doors.py`.

## What was run
| run | result |
|---|---|
| `sessions_model.py`, `--mutants` | 20 cases, 0 wrong; each of 8 parts removed turns a case wrong |
| `record_model.py`, `--mutants` | 12 cases, 0 wrong; each of 5 parts removed turns a case wrong |
| `attack2.py`, `mutants.py` with `rule.patch` on dfbf802919 | `DIFF 0`; `survivors 0` |
| `harness/own.py <spike>` | 14 sequences of mine: 6 in step 1 and 3 in step 4 answer otherwise than wanted |

## Step 1, revise points

1. **D:29, the rule rests on a list nobody can write today** (`architecture-unsound`). See question 3. "The builder first settles how it learns a cloud seat's session" hands the central open point to the builder. Until it is settled every Claude cloud seat is refused as not listed.
Carry: R13-GATE-writer-reviewer
2. **D:30, the reflog does not say who made a commit** (`architecture-unsound`). In a trial repository, a commit of another seat that was only checked out stands in `git reflog`, so the visiting seat would be written down as its writer. A commit made with `git commit-tree` is absent, and a fresh box knows nothing of its predecessor. Wanted: only the actions that make a commit count, and those two gaps are answered.
Carry: R13-GATE-writer-reviewer
3. **D:30, two push programs are not all of them** (`class-open`). `tools/pr/push.sh` pushes a branch itself, and cloud seats push `handoff-wip/*` with plain git, as their briefs tell them. Neither writes a row. The next seat's push is then stopped for commits it did not make.
Carry: R13-GATE-writer-reviewer
4. **D:32 and 38, a cherry-pick makes the dispatcher a writer** (`architecture-unsound`). The new id has no row, the reflog names the dispatcher, and rule 3 then refuses every reviewer the dispatcher started. Wanted: the row follows the patch (`git patch-id --stable`), and a pick without own work takes over the first writer.
Carry: R13-GATE-writer-reviewer
5. **D:34, "reproduces exactly" depends on the machine** (`architecture-unsound`). This repository has two merge drivers that live in git's local configuration. At the 14 replayed pull requests, 68 of 181 merges reproduce with the drivers and 49 without (`harness/merges.py`). The note's own counts (17, 31, 114) hold only with them. Where `gate` runs without them, 19 routine merges ask for a writer. Wanted: `ask` installs the drivers from the base, and a self-test covers it.
Carry: R13-GATE-writer-reviewer
6. **D:31 and 39, a row can call seat work a bot's** (`architecture-unsound`). A row with `bot:anything` and no review passes in the model. Wanted: a bot counts only if the name is on a fixed list and the commit's author on GitHub is that bot.
Carry: R13-GATE-writer-reviewer
7. **D:45, one more merge call must ask** (`class-open`). See question 4: `tools/audit/seat/merge_pr.sh:654`.
Carry: R13-GATE-writer-reviewer

**Proposed smallest cut.**
- 1a: the old way goes (Appendix C, first part). It needs no rows, and it is what the seven merges went through. Main requires `gate`, and that program switches the rule off around its merge.
- 1b: each seat writes its session's hash once, at its start. The reviewer's hash must differ from the writers'. Missing means report, not refuse, until two days show no healthy case hit.
- The parent rules wait until parents can be known.

## Step 2, approved
The patch applies to today's main, changes no answer on the stored cases, and only prints. No revise point.
- Note for the fixer: the draft pull request must be closed after the trial, and the body says so.
Carry: R13-GATE-one-door

## Step 3, approved
- Note for the seat: write down how many scripts run side by side. The note expects 160 minutes one after another and asks for under 90, so the answer depends on that number. Run it twice if the first lands between 80 and 100.
Carry: R13-GATE-test-box

## Step 4, revise points
It may not start before steps 1 to 3 in any case (D:11).

8. **D:105 and V9, a green record can be used again after a red one** (`architecture-unsound`). The signed fields hold no number. A copy of green number 1 pushed as number 3 after a red number 2 has a valid signature. Read from the field list, not run. Wanted: the number is a signed field and must equal the ref's.
Carry: R13-GATE-test-box
9. **V9, deleting the last record is invisible** (`architecture-unsound`). Green 1, red 2, then 2 deleted: the model passes and prints 0 red before. The same when red 1 is deleted and pushed anew. "Created and never replaced" is held by the pushing program only. Wanted: a rule on GitHub for `record/**` against deleting and moving, or the service's own log as the count.
Carry: R13-GATE-test-box
10. Note: the model reads a script with an empty return code as green. The text (D:129) asks for 0 and is right; make it a self-test case.
Carry: R13-GATE-test-box

## The six points of the earlier review
| point | now |
|---|---|
| 1 base branch | answered (V4) |
| 2 empty list | answered (V6) |
| 3 red replaced by green | half: overwriting is refused, deleting and copying are not (8, 9) |
| 4 cost | figure corrected; the time is step 3 |
| 5 what goes with the unit | answered (D:86 to 88) |
| 6 the limit | the sentence is there; the dispatcher's list is not available (1) |

## Question 2: healthy cases in daily work
| case | refused? | seen | what the seat must do |
|---|---|---|---|
| a fixer hands over in the middle | yes, unless the second session is listed and the first wrote rows (3) | 4 of 139 seats that reported a start on the two days started more than once; 1 of the 4 was no test box or review | ask the dispatcher for the row; the first session may be gone |
| dispatcher stacks patches by cherry-pick | yes (4) | 12 of 413 plain own commits, in 6 of the 14 pull requests, also lie under another id on a handoff ref | have another seat pick them, or a reviewer the dispatcher did not start |
| join with a hand-made conflict | no, if a listed seat does it; yes, if the dispatcher does | 113 of 181 merges in the 14 do not reproduce exactly | give the join to a seat |
| bots that push | no, if each writes its row | 5 of the 413, all `github-actions[bot]` | nothing; a bot without a row blocks the pull request |
| seat of another vendor | yes, as not listed | 1 ref moved in the two days names one | the dispatcher that started it enters the number it got back |

Limits: the first row comes from the heartbeat refs, so seats without one are missing. The 14 pull requests are counted over their whole history, not only the two days. The cherry-pick count includes rebases by the same seat. No commit of the 14 carries a seat or session trailer, so nobody can count what the dispatcher did itself.

## Question 3: can a dispatcher learn a cloud seat's session today?
For Claude cloud seats, no program in the tree does. `cloud_dispatch.py` publishes a job text and gets nothing back, and `bus.sh` stores a nonce but no session. For the other vendor, yes: `agy_cloud_dispatch.py` stores the conversation's number.
Smallest honest replacement: the queue's claim commit, which already carries `seat=<hash of the session>`, written when the job is taken. It is the seat's own statement, made before there is anything to hide, and one session taking two jobs shows the same hash. It catches mistakes, not a seat that lies. The note should call it that.

## Question 4: merge calls that do not ask
Main requires exactly one check, `gate`. That rule is active, read live on 30 December.

| way | asks through |
|---|---|
| `merge_train.py:4562`, `agy_cloud_admin_merge.py:375` | `ask`, as designed |
| `merge_pr.sh:654` | only `gate`: **add it** |
| `merge_train.py:3193`, `nightly.yml:1506` (record pull requests) | only `gate`, and their own check; bot commits |
| `dependabot-automerge.yml:128` | only `gate`; GitHub waits for it |
| web seats, `merge_pull_request` (`web-fix-wave.js`, `web-stamp.js`, `web-triage.js`) | only `gate` |
| the owner's button on GitHub | only `gate` |
| direct pushes: `stamp.py` and `hpo-ledger` | nothing, by decision 0011 |

"Only `gate`" has a gap: before the approval `gate` is green with "not reviewed yet", and it stays green until the run started by the approval reports. A merge in between is never asked who reviewed. `--admin` appears nowhere under `tools/` or `.claude/`.
- Wanted: `gate`'s text says "reviewer not asked", and the owner's button is covered by question 2 below.
Carry: R13-GATE-writer-reviewer

## Question 5: ledger/sessions
No rule on GitHub is named for it: the active ones are for main, the release tags and the toolchain branch (I read their names, not every condition). As far as I can see, anyone who can push a branch can change it. A wrong row either refuses a healthy merge or passes a self-review. A lost row refuses, and a lost ref refuses every pull request at once, bots included. Wanted: say how the ref is restored.
Carry: R13-GATE-writer-reviewer

## Question 6: "7 of 7", checked for #4967 and #5021
From origin alone it cannot be confirmed for either.
- On origin: the reviewer's short name, 9759c17b and 468ce5c4, as text in the verdict and in the approval.
- Not on origin: who wrote. No commit names a session, and all writer and verdict commits carry the same git name. In the refs searched (22,589 of 27,754) neither short name occurs outside the reviews.
- Nothing contradicts the claim. The last commit of #4967 is a merge with a conflict solved by hand in `tests/features_actuation.py`, so it does have a writer.
- Assumed: that the job texts are right. The note says so at D:25. "7 of 7" means: if those texts are right, the rule refuses all seven.

## Question 7: what can go
- From step 1: the parent rules, and the frozen list if missing rows only report at first.
- Appendix C is complete: a search found no further file that names the old way.
- From step 4: nothing until step 3 has given its time.

## For the owner
1. *Ledger write access*: decide only after step 1 is cut again; recommended is to wait; it costs you nothing now.
2. *Merges by hand*: until step 4 only GitHub's own `gate` lets a merge through; recommended is yes; by the note's figures each merge then comes about an hour and a half later, about five hours in slow cases.
3. *The old merge program*: may it go first, before the rest of step 1; recommended is yes; it costs you one approval, and that shortcut is gone.
4. *Box service host*: one machine for the timed full set; recommended is yes for this one run only; it costs one machine for up to about three hours.
5. *Gate runner host*, *record signing key*, *full queue afterwards*: these belong to step 4; recommended is not to decide them before the time from step 3 is known; it costs you nothing now.

Token count: not reported by this seat's harness.
