Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-outlet-offset-final

Model: opus because it judges a control rule on a learner against real valves.
Decision: whether R13-OUTLET-OFFSET may be opened as a pull request and merged.

Role: fix reviewer (dev/governance/roles/fix-review.md at origin/main), against the code, not the papers.
- Head: 729488a8b6c91804e7cd83cf39f4def17392c277 on refs/heads/handoff-wip/r13-outlet-offset, base main at 33fe6194ce6a. Papers: refs/heads/probe/pre-t-fix-r13-outlet-offset (RESULT.md, BODY.md). It closes issue 5807 (`@ISSUE@` in the body is 5807).
- The rule: a gap between tank and outlet proves mixing when the planned curve would itself mix (tank 2 K over it) or when the gap has grown 2 K over the least gap seen.
- Try to break it: a valve that sends cooler water at a steady offset while the tank stands still for hours; a tank cooling slowly with the valve mixing; the least gap after a restart; a slow pipe thermometer; readings missing or stale for a while; cooling; two zones with one valve each and with one shared; modes `manual` and `smart_read`; a thermometer that reads HIGH; a tank in tank. In which house does a home that v12.0.0 served well end worse, and by how much (kelvin hours, money)?
- The author measured that with a thermometer 2 K low in mild weather the home gets about 1 Kh more under 20 C than main and pays about 5 % less, which is what a right thermometer gives: confirm or refute, and say whether anyone would notice.
- In the author's 72-hour runs the learnt heat loss of a house with a RIGHT thermometer falls to 0.64 of the plant's own on main as well. Is that the test stand or a fault of the product? Half an hour at most; if it is a fault, a carry to R13-LEARNER-LAWS with the scene, else one line.
- Null control: houses without a mixing valve, and with a right thermometer, equal to the base in every published record.
- The finder's harness at both ends; your own mutants of the two conditions; entities.py and doc_claims.py whole at that exact head, by you or read in a log that names the head.
- Verdict on refs/heads/probe/pre-t-review-r13-outlet-offset-final, RESULT.md: first line INCOMPLETE until `Fix review: merge <40-hex>` or `Fix review: request-changes <40-hex>`; a `Docs:` line; at most 40 lines; every note ends with a Carry to a live group or `dismissed: <reason>`.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. Publish each settled finding at once on the verdict ref. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-outlet-offset`