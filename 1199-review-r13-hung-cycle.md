Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-hung-cycle

Model: opus because a hung cycle could leave a pump off in winter.
Decision: whether v12.0.0 and the coming v12.0.1 have a path by which a cycle never ends and the pump stays as it was last told; if so, whether the repair joins v12.0.1 (last push 16:00Z on 2 January) or v12.1.

You verify one claim about tvofi/heatpump_optimizer, at refs/heads/fix/r13-repairs-v12-0-1 c30f79a4c502 (the release tree of v12.0.1) and at the tag v12.0.0. The claim, made by reading: in a house without a timed switch, an update cycle or a solve that never returns leaves the pump off for good, because the exit for an old plan runs from the cycle only.
- Try to refute it first. Name every await and every worker call in one cycle, whether a time limit bounds it, and what the minute tick still does while a cycle hangs (the plan's age, the exit for an old plan, the next cycle). Then make it happen in the test stand: a service call to the pump that never returns, a price or weather request that never returns, a worker that never returns, the store's save that never returns; for each: what stands on the pump after 30 minutes, 2 hours, 8 hours, and whether Off and a restart still work. Null control: the same with a call that fails at once.
- If a path is real and one small, contained repair closes it in every house (the tick owning the exit, or a time limit on the one call), build it on refs/heads/handoff-wip/r13-hung-cycle from c30f79a4c502: failing test first, null control, tests/structure.py, scoped gate; no new setting, no raise. If it needs more than about 40 lines of product code, do not build it: describe it.
- RESULT.md on refs/heads/probe/pre-t-review-r13-hung-cycle, first line INCOMPLETE until `Verified: real <path>` or `Verified: refuted`; BODY.md and the issue's text if real (facts only). By 12:00Z say where you stand.
- Normal effort: no helpers, nothing speculative beyond this brief; long runs in the background and one wait for all of them. Push INCOMPLETE within ten minutes and work in progress at every finished step, with a STATE.md (done, next, ruled out) on your result ref. PROGRESS.log and heartbeat on your comms ref as the seat kit says. Paths under /srv in the refs you read are on a machine you cannot reach: take what you need from the refs or make it again.
- No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path, no opinion on anything but code, tests and measurements. A question only the owner can answer: decide it by the standing rulings and write it under "Decided in the owner's place".


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-hung-cycle`