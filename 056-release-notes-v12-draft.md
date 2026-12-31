Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# release-notes-v12-draft

Model: sonnet because the content is given and each sentence is checked against the code.
Decision: the text of the release notes of v12.0.0, ready before the tag.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Fetch the refs named below. No pull request, no push to any branch but your own result ref. Publish a checkpoint after each part; the first line of RESULT.md is INCOMPLETE until you are done.

Write a draft of the release notes for v12.0.0, for users of the integration, plain English, in the form RELEASE_NOTES.md has at main (read its last five entries and tools/release/stamp.py for what the stamp refuses). It covers every merge since the tag v11.3.5 plus two that are still coming: the late repairs (3321d46ddb) and the big batch (d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc on refs/heads/probe/pre-t-brc-preview-1925). List every merged pull request the stamp will ask for (its own check tells you).
Begin with what an owner must do or will notice:
- The month in which v12.0.0 is installed shows no savings figure (REFERENCE_BASIS 6 to 7).
- Combi stores are now modelled in layers and follow the rules of a separate tank; a store maximum of 55 C gives a warning; hours in which the pump was held off can be released earlier; the attribute dhw_split is gone.
- Since v11.3.4 combi houses without a circuit around the valve paid more on cold days than on v11.2.0; v12.0.0 takes that back. Leave the figure as [FIGURE], it is measured on the frozen head.
- The repairs of #5016 and #4967.
Check every sentence against the code at the commit that brings it, and say in a table which file and line shows it. A sentence you cannot show is left out and named. Claim no saving. Do not touch VERSION, the manifest or RELEASE_NOTES.md: the draft goes into NOTES-v12.md on your ref, beside RESULT.md.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `release-notes-v12-draft`