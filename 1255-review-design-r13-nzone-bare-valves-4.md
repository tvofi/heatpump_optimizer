Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-design-r13-nzone-bare-valves-4

Model: opus because a wrong limit here can freeze a room; on the critical path.
Decision: whether R13-NZONE-BARE-VALVES may be built, and which figures the owner is shown before it is.

Role: design reviewer (dev/governance/roles/design-review.md at origin/main), the re-cut after three reviews: refs/heads/design/r13-nzone-bare-valves-3 3285ed1a4c65599915e46b0265ed339fcda7f661, delta from 0a9239dd91cd. The designer's account: refs/heads/probe/pre-t-design-r13-nzone-bare-valves-4 RESULT.md. The review it answers: refs/heads/probe/pre-t-review-design-r13-nzone-bare-valves-3.
1. The figures first, recomputed with a harness of your own, since the owner decides on them: for an unproven open-or-shut valve from +5 C and a position valve at 25 % from +2 C, the share of crashes that bring a room with its door shut under 5 C, and under 0 C, within 3, 7 and 14 days, and the coldest room. The former review gave 1, 4 and 11 %, the designer now 0.7, 5.7 and 14.1 % and 21.8 % for the position valve: why do they differ, and which are right? Write these in RESULT.md as soon as they stand, before the rest.
2. The same table for two alternatives, with the yearly gain left: every unproven valve keeps at least 40 % flow and an open-or-shut one is not used; and a lowering that looks seven days ahead in the forecast instead of 24 hours.
3. He did not run the change from mild to cold on the plant, and took the forecast as perfect: run it on a few houses, with a forecast 3 K too warm.
4. One rule for all houses; homes without bare valves the same to the last bit; the two numbers in one place; the texts for the person are true.
- Result: RESULT.md (at most 30 lines) on refs/heads/probe/pre-t-review-design-r13-nzone-bare-valves-4, first line INCOMPLETE until `Design review: approve <40-hex>` or `Design review: revise <40-hex>`; every note ends with a Carry to a live group or `dismissed: <reason>`.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to the design branch, plan/r13 or the roster, no attribution line, no machine path.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-nzone-bare-valves`