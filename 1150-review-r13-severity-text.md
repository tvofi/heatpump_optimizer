Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Fix review: R13-SEVERITY-TEXT (policy text)
Model: opus because it binds every finder, verifier and judge of later rounds
Role: fix reviewer (dev/governance/roles/fix-review.md at origin/main), independent of the fixer. Head 5841b72fa83b9918f6a8022e119c73ecd5118146 on refs/heads/handoff-wip/r13-severity-text, base 4989674191b5. Fixer's result with BODY.md, TITLE.txt, probe_once.py: refs/heads/probe/pre-t-fix-r13-severity-text. Group: its entry in PLAN/roster/wave-r13-groups.json and ADR-R13-017 on refs/heads/plan/r13. The approved definition: DEFINITION.md on refs/heads/probe/pre-t-study-r13-severity at 1f0284159f.
Check: (1) the words in COMMON.md are the approved ones, and no other file now says something else about severity (search every role contract, dimension brief, audit workflow and README); (2) what was cut from COMMON.md, judge.md, D1, D4, D12 and D16 to pay the caps: name each sentence that carried a duty and is gone; a lost duty blocks; (3) RCA-R13-2's levels stand in D1, D2, D4, D12 and D16 without contradiction; the two shortened ones (D4, D16) still mean the same; (4) rate five judged findings of round 13 of different kinds by the new text alone and compare with PLAN's rerated table (source/RERATED.tsv): a different level for the same facts is a fault of the text; (5) policy_lint, prepr as the fixer ran it, TITLE and BODY by the contract check. The steps named as not done (schema fields, audit-find.js, audit-verify.js) are carried to R13-AUDIT-UNIVERSE and are no fault here.
Result: RESULT.md on refs/heads/probe/pre-t-review-r13-severity-text, first line INCOMPLETE until `Fix review: merge <40-hex>` or `Fix review: request_changes <40-hex> <reason>`, a `Docs:` line if owed, at most 45 lines, each note with a Carry. Push INCOMPLETE within ten minutes. No comment on GitHub, no pull request, no machine path, no opinion on anything but code and text.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-severity-text`