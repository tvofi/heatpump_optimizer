Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-evaluation-r13-texts

Model: sonnet because each of the 22 replacements is given word for word and a diff shows whether it landed.
Decision: the evaluation's second review pass, after which the owner's rulings go in; round 13's finders wait for it.

tvofi/heatpump_optimizer. File dev/audit/yardstick/round13/EVALUATION.json at 956bd5554af310f93f3767a3b83bdee907f9b03f (refs/heads/eval/r13). The review: refs/heads/probe/pre-t-review-evaluation-r13, section 6, texts 1 to 22 (d848f65b2ba0939fce07948cfa2dbf68aa197bfe).
1. Apply all 22 as written, by a script that asserts each old text occurs exactly once in its field. Where one does not match, stop at that item, apply the rest, and name it.
2. Nothing else changes: the parsed file before and after differs in exactly the named fields. Print the list of changed paths.
3. No ruling, decision, `gates_finders` or review field is filled in.
4. `python3 -I tools/audit/check_scopes.py --repo . --ref <new head> --round 13`: the same 20 gaps as before.
Push as a child of 956bd5554a to refs/heads/eval/r13 (fast-forward). RESULT.md on refs/heads/probe/pre-t-fix-evaluation-r13-texts, first line `Fix done: <head in 40>`, then the changed paths. No pull request, no attribution lines.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-evaluation-r13-texts`