Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# join-r13-measures-honest

Model: sonnet because the work is spelled out by the review and checked by the tests.
Decision: whether the approved R13-MEASURES-HONEST can open as a pull request behind the write door.

Role: fixer (dev/governance/roles/fixer.md at origin/main), a join and no new behaviour. Approved head: a984a235195c2c1af6ad405b2321af814db8aefd; its review, which spells out the one conflict and the two notes: refs/heads/probe/pre-t-review-r13-measures-honest-d RESULT.md.
- Start from a984a235195c; merge the newest head of refs/heads/handoff-wip/r13-write-door-joined (it holds main and is the change that merges before yours; fetch it again before your last push). The conflict in `_apply_comfort_weight`: exactly as the review writes it. Any other conflict: keep both sides' behaviour and read the result back against both parents.
- The two notes of the review: the line `Payments tried:` and the right figures in BODY.md; the stale sentence in tests/structure.py.
- Whole, at the joined head, each to its own exit code and count line: entities, features, features_surface, features_actuation, features_cycle, doc_claims, structure, the typing ruler, `tools/audit/enumerate.py --self-test`. No budget above the three rows the review allows, at their measured values.
- Push to refs/heads/handoff-wip/r13-measures-honest-joined. BODY.md (every heading `node tools/policy/policy_lint.mjs --pr-body` asks for, 0 errors), TITLE.txt and RESULT.md (at most 15 lines: the head, each conflict and its answer, the runs) on refs/heads/probe/pre-t-join-r13-measures-honest. First line `Ready: <40-hex>` or `INCOMPLETE`.
- Normal effort: no helpers, nothing beyond this brief; independent long runs side by side in the background and one wait for all of them. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-measures-honest`