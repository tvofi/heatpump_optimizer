Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-ha-deps

Model: opus because an automatic merge of dependency updates is judged, and a wrong yes reaches every later round.
Decision: whether the two prepared changes for Home Assistant dependencies may become pull requests right after v12.0.0.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Round 13 preparation: nothing here merges before v12.0.0 is tagged. No pull request; push to your own result ref only. Publish a checkpoint after each part; the first line of RESULT.md is INCOMPLETE until you are done. You wrote none of it. Review only, dev/governance/roles/fix-review.md at main.

PR 1: 2814d8740e6 on handoff-wip/r12-post-v12-ha-deps-pr1 (decision 0011's amendment, CODEOWNERS, Dependabot, nightly action, typing_ruler.py). PR 2: 4ca626ed8f1 on handoff-wip/r12-post-v12-ha-deps-pr2 (.github/workflows/ha-typing-bump.yml, tools/ci/ha_typing_bump.py). Both were cut from 55c2b7f0085; main has moved.
1. The purpose: a new stable Home Assistant version raises the typing pins by itself, and merges by itself only when every condition holds. Go through each condition: what makes it true, what happens when it cannot be read, can a branch or a changed file make it true?
2. The switch HA_TYPING_AUTOMERGE is off until a dry run has been read. Off means what, exactly? Give the exact steps of that dry run and what its output must show.
3. Do both still apply to main and pass their own tests there (tests/entities.py, the typing census, the tools' self-tests)? List conflicts.
4. The workflow's permissions, pinned actions, and which token does what. A weakness that could be used by an outsider is not written on any ref: write only "one point for the owner" and stop there.
Verdict per change: `approve`, or findings with file, line, case and smallest repair.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-ha-deps`