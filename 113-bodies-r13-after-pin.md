Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# bodies-r13-after-pin
Model: sonnet because the template and the checker decide what a pull request text must hold.
Decision: whether the lead opens these five pull requests at once, so that their tests run while the finders start.

Write pull request texts only. Change no code, open no pull request, write no comment. The five changes are built and reviewed `merge` or in delta review:

| folder | commit | branch it lies on | review |
|---|---|---|---|
| `off-newer-choice` | `ab997709dd1fe8b33223c3092734f4e1debccb07` | an ancestor of `refs/heads/handoff-wip/prework-r13-two-rules-and-bad-input` | the review refs `refs/heads/probe/pre-t-review-*` that name this commit |
| `four-small-faults` | `19c40b7126bc0add9fa9bcfa375561e59991ea34` | `refs/heads/handoff-wip/prework-r13-two-rules-and-bad-input` | `refs/heads/probe/pre-t-review-r13-four-small-faults` |
| `records-5` | `5857cebf8141252942b2d8038ba7706cd2dc5e31` | `refs/heads/handoff-wip/r13-records-5` | `refs/heads/probe/pre-t-review-r13-records-4` and `refs/heads/probe/pre-t-records-r13-5` |
| `plant-build-speed` | `fcd04fa7899e037e1bb7dd342ad683d4f01091ff` | `refs/heads/handoff-wip/r13-plant-build-speed` | the review refs that name it |
| `loops-end` (new text for pull request 5038) | `3614f1660a590afcf6bd12d9b5ffb0045eeb79d3` | `refs/heads/handoff-wip/r13-loops-end-6` | `refs/heads/probe/pre-t-review-r13-loops-end-6` |

For each folder write `BODY.md` and `TITLE.txt`:
- Follow `.github/PULL_REQUEST_TEMPLATE.md` and `checkPrBody` in `tools/policy/policy_lint.mjs`. Run that checker on each body, against that head, and put its output in `CHECK.txt`. It must pass.
- The builder's result and the review give the facts. Take a figure over only with its command. State what was not run.
- Where one change is an ancestor of another, the later body says so and its diff is the part of its own.
- No closing word before an issue number unless the issue's own "Done when" is fully met by this commit; else write "leaves #N open".
- Every finding or friction line ends with its `Carry:` marker; the named group must be live on `refs/heads/handoff/audit-r13-roster`.
- Each red required check of the branch's earlier runs is answered under `## Red checks`.
- No attribution line, no opinion, no machine path, no person's name but "tvofi".
- If you find that a commit is not covered by a `merge` review at that commit, write it in the first ten lines of `RESULT.md`; still write the body.

`RESULT.md` starts with one line per folder: ready or not ready, and why.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `pr-bodies`