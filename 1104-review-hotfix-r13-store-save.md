Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-hotfix-r13-store-save

Model: opus because every review of product code is on opus.
Decision: whether D1-s2-71 (#5143) goes into v12.0.1 on 2 January.

You are the fix reviewer (dev/governance/roles/fix-review.md at main), detached worktree, of refs/heads/handoff-wip/r13-hotfix-store-save at f18e685fe34e39622ea273a71079d103f9166a6f, against its base on refs/heads/handoff-wip/r13-hotfix-joined. Builder's record: refs/heads/probe/pre-t-hotfix-r13-store-save. Finding: issue #5143.
Rule: no saver builds its payload from defaults while the startup load is still under way. The form is ADR-R13-010 (ADRS.md on refs/heads/plan/r13). All TEN savers of the finding, each with a failing test; the architect tried two. Look for an eleventh by the finding's own rule. Nothing may hang: a load that fails or never ends still lets Home Assistant stop, and a save wanted meanwhile is not lost.

Attack: the finder's harness (not the fixer's) at both ends; houses that had no fault, compared exactly; sibling places with the same fault; the first hour after updating from v12.0.0, with its stored data; a restart in the middle. Draw your own mutants of the new lines.
RESULT.md on refs/heads/probe/pre-t-review-hotfix-r13-store-save, first line INCOMPLETE until done, then `Fix review: merge <40-hex>` or `Fix review: request_changes <40-hex> <reason>`, one line per point with what settles it, at most 60 lines. Long runs in the background. Facts only; no comment on GitHub, no push to the branch.
The builder works on another account that may have stopped: do not wait for it. Its base is now on main (#5792, 4989674191b5). What its RESULT.md names as still running (scoped gate, mutation table, closures) you run yourself if it has no result there when your own points are settled; say which of them you ran. Save partial results in RESULT.md as you go.
The finder harness is on refs/heads/probe/r13-find-D1-s2-neon at dev/audit/rounds/round13/D1/s2-twin/h_m2_races.py; the builder did not find it, so running it at both ends is yours.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-hotfix-r13-store-save`