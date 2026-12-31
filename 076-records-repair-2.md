Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# records-repair-2

Model: sonnet because a reviewer spelled out every replacement and each has a check.
Decision: are the closing records, the notes and finish.sh ready for the reviewer's second look?

tvofi/heatpump_optimizer, full history. Records branch: refs/heads/handoff-wip/r12-m4-ready at 683dda074a8f12d357013a05e8cfdab3196d5d35. Review: RESULT.md on refs/heads/probe/pre-t-review-records-v12 (29b6427e57); finish.sh and NOTES-v12.md: refs/heads/probe/pre-t-records-last-pr (d10a62593c), the newest.
1. On the records branch: B1 and N1 to N13 as the review writes them; check each replacement against the source it names before you write it, and say where it is wrong. N2: the lead's session has compared every quote with the owner's messages, and all of them stand; write the sentence the review proposes. The quotes under "yes to all three" are the question's words, which he answered with "yes to all three": the entry must say so, with comment 8241494719. N3: "[...]".
2. NOTES-v12.md: N14 to N17. Cold days: the wording without v11.2.0. Savings: "in a simulated house, over four days". P1 (the notice combi_store_direct_slab) is being repaired in the last small pull request: its sentence is a marked part `notice` for --parts, like the others.
3. finish.sh: F1, F2, F3 where the newest version still has them; each with the reviewer's own planted fault, shown refused.
4. The two entities.py reds of the rehearsal ("no github remote on origin"): show that they are gone in a clone with the real origin, without a push.
5. policy_lint.mjs (and --budgets), brief_lint.mjs, rules_sync --check, doc_claims.py, entities.py on the branch.
Push the records commits to refs/heads/handoff-wip/r12-m4-ready (forward only); finish.sh, NOTES-v12.md, objective-logs/ and RESULT.md to refs/heads/probe/pre-t-records-repair-2, first line INCOMPLETE until done; one table: finding, what was written, where. No pull request, no comment.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `records-repair-2`