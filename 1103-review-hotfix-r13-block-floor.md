Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-hotfix-r13-block-floor

Model: opus because every review of product code is on opus.
Decision: whether D17-s3-02 (#5108) goes into v12.0.1 on 2 January.

You are the fix reviewer (dev/governance/roles/fix-review.md at main), detached worktree, of refs/heads/handoff-wip/r13-hotfix-block-floor at a5659b528068c89df7bed69889e175335e3ab58c, against its base on refs/heads/handoff-wip/r13-hotfix-joined. Builder's record: refs/heads/probe/pre-t-hotfix-r13-block-floor. Finding: issue #5108.
Rule: Block Space Heating holds the heat off down to the documented economy floor (comfort floor less 1.5 K, README.md) and not to 15.25 degrees. Houses with another comfort floor, per zone, and the 15-degree frost guard keep working. Two checks in tests/features_actuation.py expect the old floor: change them, and say so in the body. This changes behaviour on updating: write the sentence for the release notes.

Attack: the finder's harness (not the fixer's) at both ends; houses that had no fault, compared exactly; sibling places with the same fault; the first hour after updating from v12.0.0, with its stored data; a restart in the middle. Draw your own mutants of the new lines.
RESULT.md on refs/heads/probe/pre-t-review-hotfix-r13-block-floor, first line INCOMPLETE until done, then `Fix review: merge <40-hex>` or `Fix review: request_changes <40-hex> <reason>`, one line per point with what settles it, at most 60 lines. Long runs in the background. Facts only; no comment on GitHub, no push to the branch.
The builder works on another account that may have stopped: do not wait for it. Its base is now on main (#5792, 4989674191b5). What its RESULT.md names as still running (scoped gate, mutation table, closures) you run yourself if it has no result there when your own points are settled; say which of them you ran. Save partial results in RESULT.md as you go.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-hotfix-r13-block-floor`