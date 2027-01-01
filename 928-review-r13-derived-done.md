Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-derived-done

Model: opus because the rule decides what the whole programme believes is finished.
Decision: `Fix review: merge <sha>` for the rule that a group reads done only when every carry is proved on main, or what blocks it.

You are an independent fix reviewer (dev/governance/roles/fix-review.md at main); you wrote none of it. tvofi/heatpump_optimizer, full history. Code cbb8ba20643 on refs/heads/handoff-wip/r13-derived-done (its report is the commit above it, fef53619c59, RESULT.md and ev/); base dfbf802919.
Why it exists: in round 12 some 19 groups and 13 issues were marked closed by hand while their work was not on main.
1. Attack the rule: how can a group still read done with work missing (a commit that touches a listed file and does something else; one commit named for every carry; a commit reverted later; a mark written straight into the file; an old copy of the roster), and how can finished work read open for ever (a squash, a re-cut batch, a carry that needs no code, a group with no carry)? For each: how likely here, and is the way out simple for a person or a seat?
2. Every reader and writer of a group's state (roster_lib, roster_edit, roster_queue, postmerge, closeout, replan and the plan pages, gantt, the overlays under tools/ that call them): does each use the one rule, or keep a second?
3. Its point list "To settle before merge": rule on each with a reason.
4. Speed: git is asked per commit; time a load of the real roster with and without, in a cold and a warm clone, and in a shallow one.
5. Remove each condition in turn; a self-test goes red. The self-tests of the changed files and of their callers, side by side.
6. Rosters up to round 12 must read exactly as before: compare every wave roster in the tree.
RESULT.md on refs/heads/probe/pre-t-review-r13-derived-done, first line INCOMPLETE until done, then the verdict line with 40 characters. No pull request; nothing merges before v12.0.0.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-derived-done`