Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-finder-scope

Model: opus because it is policy that decides what every later round looks at.
Decision: `Fix review: merge <sha>` for two commits that go into round 12's records before the tag; round 13's finders read them from it.

You are an independent fix reviewer (dev/governance/roles/fix-review.md at main); you wrote none of it. tvofi/heatpump_optimizer, full history. Head 40656e6acd23b24a27e4bed7667192ad3ef4ec81 on refs/heads/handoff-wip/r12-finder-full-scope; base 78159ae753efc3c98bc35ff8166afaafa8f48f9b on refs/heads/handoff/r12-m4-joined. Read only the difference.
The owner's ruling, 31 December: "All finders, in every round, should always cover the full universe of that dimension. Rerunning on old ground can find new bugs."
1. Does each changed text say what the ruling says, no more and no less? Then search dev/governance/, dev/audit/, .claude/workflows/ and tools/audit/ for any other text or code that lets a finder skip ground (rotation, unfinished, samples, a cap on findings, "only changed files", earlier coverage). Name each with its line and the words you would put there; repair none.
2. Commands named in the texts: run each and see that it prints what the text says.
3. The scopes: tools/audit/check_scopes.py at the head; is any product file in no scope of a dimension that names it?
4. tests/entities.py, policy_lint, brief_lint, rules_sync, the budgets, the wave-script checks: green, or red at the base too.
RESULT.md on refs/heads/probe/pre-t-review-finder-scope, first line INCOMPLETE until done, then the verdict line. 40 minutes.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-finder-scope`