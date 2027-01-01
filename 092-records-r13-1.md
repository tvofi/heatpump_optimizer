Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# records-r13-1

Model: sonnet because the facts are given or stand in the tree and the policy lint checks the form.
Decision: the first records pull request of round 13 can open once pull request 5036 has merged.

tvofi/heatpump_optimizer, full history (fetch --unshallow, all heads and tags). Read CLAUDE.md, dev/governance/rules/writing-for-agents.md, delivery-status-tracking.md and .github/PULL_REQUEST_TEMPLATE.md at main. Two files, one commit each, on main d04c3bef186f3f4df0bc8d4eead12773a32b869c joined with refs/heads/records/r13-rosters.

1. dev/programme/HANDOVER.md for v12.0.0 and round 13. `updated-for:` names the newest merge on main that is no stamp. Round 12 is released (v12.0.0, tag at d04c3bef18), round 13 is open, its roster dev/programme/rosters/wave-r13-groups.json, branch handoff/audit-r13-roster. Correct every sentence that still speaks of round 12 as running or of v11 as the release; cut what is spent. Durable facts only; running seats and open heads stay on #3394. It must not grow: `policy_lint.mjs --budgets`.
2. dev/programme/RULINGS.md: from the list below, each ruling that still binds round 13 or later, in tvofi's words, dated, under a heading for round 13, with the group or path it binds in parentheses. Leave out: what an entry on main already quotes (grep each quote first), what a policy file states, what was only about shipping v12, words on how the card pictures should look that the approved design already carries (one entry for the approval, naming R13-CARD-HOUSE). Where a later ruling replaces an earlier entry, move the earlier one to the closing list naming its successor. The three stress and release rulings of 2026-12-30 are spent with v12.0.0: closing list or dropped if main has them.
3. BODY.md by the template and TITLE.txt; no attribution lines, no session link, no opinion of a person.
4. brief_lint, policy_lint with --budgets, tests/entities.py, prepr.sh scoped.

Push the head to refs/heads/handoff-wip/r13-records-1; RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-records-r13-1, first line INCOMPLETE until done, then `Ready: <head in 40>`; in RESULT.md one line per ruling left out, with the reason. No pull request.

## The list
- 2026-12-30 (R12-ONE-ENGINE-P3 with the batch): "yes, do as you recommend", to: speed patch first, then raise only the stress.py limits still exceeded, only to measured values. Goes into RULINGS.md with the records merge.
  Correction, 17:30 UTC: the speed patch is commit ff974a40cf (14:08 UTC) and is an ancestor of 22fe976d3a, the tree measured as "head" in probe/pre-t-measure-brc-three-limits. Its gain is inside the medians 39.4, 54.4 and 70.8 and is not still to come, as the recommendation tvofi answered had said. On present figures all three limits would be raised, to the highest of 11 readings about 64 to 68 for the first two and about 91 to 93 for light_new/winter (that box), not one limit to about 83. So: the numbers from the frozen head go to tvofi before any raise is pushed.
- 2026-12-30, 18:00 UTC (every session): "run long scripts in the background so you stay responsive". Goes into RULINGS.md with the records merge.

### 30 December, evening (tvofi, verbatim)
- "Also, any job planned for round 13 that can be prepared without delaying round 12 closure and/or cause excessive rework can be started in parallel now to make the round 13 effective"
- "Do not dispatch finders for round 13 yet, only fixers and designers and their reviewers. You may also retry the card polishing mockups on the model that is strongest in visual design, using any design tools it needs." and: "Take opus 5.6 high effort"
- "I thing the closures script timeout has to be increased" (150 to 210 minutes, 25912934516, lands with the late repairs)

### 2026-12-30, about 20:21 UTC, card design (Round 13)
tvofi: "I want "the house" concept, have the same seat develop it further, I don't want it to remove the process flow or the setup boxes on the setup tab( it may change thematic details only on these elements) or the planned vs actual charts (on the health or advisor tab)". Work: r13/card-polish/house/, designer a67707fa4bc3c1392; an independent design review before any building; building waits until after v12.0.0.
tvofi, a few minutes later: "Also make sure it is designed for the full n-zone model" (sent to the designer; read against the big batch preview d3371c25c8).

- 2026-12-30, on the card design (with the earlier two): "I want it heavily insured by the existing card but with the ahouse graphs etc" (reading: heavily inspired by).

- 2026-12-30, on the card design: "It may move things around and it may change colors within the integrations documented design voice".

- 2026-12-30, on the interim card pictures: "Card looks good but the mobile version is very tall, I suggest making the house and graphs and/or the boosts collapsible or condense the kpi tiles".

- 2026-12-30: "V12 does not ship without the big batch, there is no point in either stamping a version bump or start a new round without it, but please be proactive, pragmatic and flexible to make it land as early as possible, local workarounds on instrument failures allowed as usual" (the fallback without the batch and the patch-release fallback of plan v51 are off).

- 2026-12-30 (card, R13): "The design looks better, my main input is that the temperature numbers in the house overlaps with other lines in a messy way, and that the designer should make sure all elements in the card are aligned and placed in a balanced way, and that the amount of colors should be balanced, it is a bit too much red vs the integrations signature blue now"

- 2026-12-30 (card, R13, colour): "I didn't mean that drastic. Heat might still be represented with warm colors, but must be balanced up with at least some of the signature blue. So keep warm colors representing heat in the graphs and the house, but make other elements blue to compensate" (narrows the earlier "a bit too much red" remark).

- 2026-12-30 (card, R13): "I like version A best. one small thing, also present on todays card, the time inpus fields are not aligned. Also, I would like to see all the card tabs before it is sent for design review" (version A is "blue lines"; no design review before he has seen every tab).

- 2026-12-30: "Make sure everything you and antigravity does makes optimal use of prompt cache and has optimal token use" (one watcher, orch-claude/one_wake.sh, replaces the heartbeats and the 12-minute night cron).

- 2026-12-30 (card and plan, R13): "Yes, the card may go to design review. Only one small thing, the process view has a pipe that leads to nowhere. Up to the fixer to solve. The fix for this, including the other R13 planned items (including the full N-zone model implementation) will go to the R13 architect planner, to plan optimally together with the finders issues and his architecture score and objective function convergence goals."

- 2026-12-31 (R13-OWNER-CI-TIME): "One group I want in round 13, a CI optimization group. It should aim for safely reducing the median CI time by 30-50%, by for example scopeing both which scripts run and which parts of scripts run, sharding, ideally dynamic sharding, eliminating waiting time, among other improvements. Both github, cloud and standin ci in scope"

- 2026-12-31 (round switch): "Also make sure everything is ready for a clean switchover (including plan tools, roster etc) to r13 as soon as r12 closes" (runbook and rehearsal in r13/switchover/).

- 2026-12-31 (R13-OWNER-CI-TIME, dynamic sharding): "machines take the next block from one shared list, so none sits idle. GitHub, cloud and stand-in CI all use the same list." not sure this is possible? What I meant with dynamic sharding was that ci rebalances itself by moving shards blocks as test script length increases (the live shared list is dropped; shards are rebalanced from recorded block times).

- 2026-12-31 (finders, every round): "All finders, in every round, should always cover the full universe of that dimension. Rerunning on old ground can find new bugs" (coverage records of an earlier round never narrow a finder's scope; restates 2026-11-13).

- 2026-12-31, 00:55 local (night order): "Going away for the night. Try to land the big batch or even close the round when im away, if at all possible"

- 2026-12-31, the card design "the house" (r13/card-polish/house/): "Card looks great and I want it built that way. Minor detail, nothing happens when why now is expanded"
- 2026-12-30, on plan v51, "yes to all three": (1) "An exception for `stress.py` in the first merge and the big batch. It goes red because many plans change, not because anything is slow. In return, speed has to be proven against two older versions, every case that can't be compared is listed, and the final run has to compare all 54 cases."; (2) "Fully green" means `gate` green in a full run, a red `ci-ratchet` gets its cause in writing and does not stop the release; (3) the release comes before the branch clean-up, the records before the release. (Posted on #3394, 31 December.)

### 2026-12-31, finder scope: decided by the orchestrator under the ruling on full coverage, to be told
- D15 owes every bundle in the register, older ones too; a round with no bundle leaves D15 open until the reason is accepted by name; round 12, trimmed by his own order, stays outside the closing check.

- 2026-12-30 (which seats may run before finders): "Do not dispatch finders for round 13 yet, only fixers and designers and their reviewers." To RULINGS.md with the next records pull request.

- 2026-12-31 (start of round 13's finders; replaces "Do not dispatch finders for round 13 yet" of 30 December once the conditions hold): asked "May I start the finders as soon as that's the case, without asking you again?", answered "Yes". The case: evaluation reviewed, ruled and merged; the full-coverage rule on main; the three Home Assistant dependency changes on main; the baseline pinned with architecture score and scopes check. To RULINGS.md with the next records pull request.

- 2026-12-31, three decisions as put to tvofi and answered "1. Yes. 2. Yes, but any remaining carries must also be routed to live groups. 3. Accept." To RULINGS.md with the next records pull request.
  1. Home Assistant updates merge by themselves 24 hours after a release at the earliest, not 6; and automatic merging (HA_TYPING_AUTOMERGE) may be switched on after a trial run the lead has checked.
  2. A dismissed or moved carry settles a group only beside at least one implemented one. The second half of his answer is no new ruling: dev/governance/rules/finding-propagation.md already sends every remaining carry to a live group (tvofi, same day: "this is not an addition, it is existing policy"). RULINGS.md gets the first half only.
  3. The exemption valve_storage_low_target (+0.124 % cost) in v12 is accepted.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `records-r13-1`