Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-beta-channel

Model: opus because the change reaches the release tool and two workflows.
Decision: whether R13-BETA-CHANNEL merges after v12.0.1 and the first trial version can be cut.

You are the fix reviewer (dev/governance/roles/fix-review.md at main), detached worktree, of refs/heads/handoff-wip/r13-beta-channel at 00578b12712991cfc04ee4bc90a3c4bac638456f, base origin/main 4989674191b5. Builder's record: refs/heads/probe/pre-t-fix-r13-beta-channel. Do it on copies with local origins only: never push a tag or a release to GitHub.
Attack: a regular stamp behaves exactly as before, with and without trial tags beside it; a trial from a red main; a second trial with nothing new; the eleventh; a trial while a regular stamp runs; what a home on a trial is offered when the real release comes, and how it goes back; every reader of the newest `v*` tag in the tree (git grep) that now meets a `-beta.N` tag. Draw your own mutants of the new lines. The text for users (README) must name the HACS switch correctly.
RESULT.md on refs/heads/probe/pre-t-review-r13-beta-channel, first line INCOMPLETE until `Fix review: merge <40-hex>` or `Fix review: request_changes <40-hex> <reason>`, a `Docs:` line if owed, at most 60 lines. Say in it whether BODY.md is missing: the builder left none. Long runs in the background, partial results as you go. Facts only; no comment on GitHub, no push to the branch.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-beta-channel`