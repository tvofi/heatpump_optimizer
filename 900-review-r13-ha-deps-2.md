Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-ha-deps-2

Model: opus because the code merges by itself, without a person, once it is switched on.
Decision: whether the two Home Assistant update pull requests may be opened right after v12.0.0.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Contract: dev/governance/roles/fix-review.md at main; its verdict form binds. You wrote none of it and did not write the first review. Preparation for round 13: no pull request, no dispatch of a workflow, no secret, the switch HA_TYPING_AUTOMERGE stays as it is.
Heads: PR 1 bcf4edc21f71b8455b3769f7038d8eddad33936c (refs/heads/handoff-wip/r13-ha-deps-pr1), PR 2 d1e272d0477df0809bd6b8be008d573ffe732f5b (refs/heads/handoff-wip/r13-ha-deps-pr2, contains PR 1). First review: 1ed50e6f29; the builder's answer: bea4617ecb862150213790c0438867f61f4efe7f on refs/heads/probe/pre-t-fix-r13-ha-deps.
Your result ref is exactly refs/heads/probe/pre-t-review-r13-ha-deps-2: RESULT.md, first line INCOMPLETE until done, then one verdict line per pull request with its sha. A checkpoint after each part.
1. F1 to F4, N1 to N5, P1 to P3: cured, with the first review's own harness or a case of yours, before and after.
2. Attack the path from a new release to main: can anything but the lock file, by the App, with a green gate at that very head, ever reach main? A moved head between approval and merge, a second commit, a renamed check, a rerun, a failed run that leaves the approval standing (the builder names that one: is it a hole while the switch is off, and when it is on?), a changed file list, a yanked or replaced release file.
3. The workflow's rights: the least it needs? What may the App's token do that this path does not need?
4. Join both heads with main dfbf802919 (git merge-tree): conflicts, and tests/entities.py, tests/typing_ruler.py, tests/structure.py, policy_lint.mjs, the closures check whole on the joined tree, exact rc.
5. What must a dry run show before the owner's agent switches it on? A list of at most eight lines.
Findings worst first, each with the smallest repair and whether it blocks.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-ha-deps-2`