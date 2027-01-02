Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-seam-feeds-final

Model: opus because it judges who owns prices, weather and event facts in every house, across 14 findings.
Decision: whether R13-SEAM-FEEDS may be opened as a pull request and merged.

Role: fix reviewer (dev/governance/roles/fix-review.md at origin/main), against the code, not the papers.
- Head: eae08981da66b897a69132b48eed30cd6302ea13 on refs/heads/handoff-wip/r13-seam-feeds; its own base is c30f79a4c5 on refs/heads/handoff-wip/r13-repairs-joined (judge the delta over that). Papers: refs/heads/probe/pre-t-fix-r13-seam-feeds (RESULT.md, STATE.md, ev/). Issues: 5090 5180 5185 5189 5219 5220 5248 5258 5262 5263 5264 5272 5395 5436; each body is the finding.
- One small commit of the lead's follows on how the account noted in the entry is stored. It is not part of this review; name nothing about it.
- The finder's harness of each issue at both ends; a finding that is closed by text alone is a block.
- Try to break: prices that stop, return, repeat a day, come in 15-minute and hourly steps, change at midnight and at both clock changes; negative and missing prices; weather gone at start, for six hours, over a restart; a weather entity without hourly data; no outdoor sensor; two price sources; an event detector on a house with no power meter. Where does a home that v12.0.0 served well end worse?
- "No reader invents 5 degrees": what does each reader do now when the outdoor temperature is unknown, and is every one of those safe in frost?
- The price queries now ask for `userId` as well: confirm from the provider's public schema that the field exists for every account; what happens if the answer lacks it?
- Null control: the sixteen houses at this exact head, published records equal where no feed is missing.
- Not run by the author: the null control over all sixteen at the last head; a scenario of tests/stress.py at its limit (judge by paired runs). entities.py and doc_claims.py whole at that exact head, by you or read in a log that names the head.
- `check scopes` refuses on two D6 seats: known, a re-cut is under way in its own branch; not a block.
- Name what the join must keep: R13-SEAM-READINGS, R13-DAY-RECORD, R13-SEAM-NOTICES, R13-SOLVE-INPUTS (read-only refs refs/heads/handoff-wip/r13-*).
- Verdict on refs/heads/probe/pre-t-review-r13-seam-feeds-final, RESULT.md: first line INCOMPLETE until `Fix review: merge <40-hex>` or `Fix review: request-changes <40-hex>`; a `Docs:` line; at most 50 lines; every note ends with a Carry to a live group or `dismissed: <reason>`.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. Publish each settled finding at once on the verdict ref. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-seam-feeds`