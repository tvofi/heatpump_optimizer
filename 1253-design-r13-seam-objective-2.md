Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-seam-objective-2

Model: opus because this changes what every home's plan pays for warmth; on the critical path.
Decision: whether R13-SEAM-OBJECTIVE may be built.

Role: designer (dev/governance/roles/designer.md at origin/main), second round, one commit to redraw. Start from refs/heads/design/r13-seam-objective 6f20c0ac05e157769dc6158b231d866d328569d4; the review to answer: refs/heads/probe/pre-t-review-design-r13-seam-objective RESULT.md. Push to refs/heads/design/r13-seam-objective, fast-forward. Commits 1, 3 and 4 stand as drawn.
1. Commit 2: take the reviewer's simpler form, `np.minimum(comfort_targets, DEFAULT_COMFORT_TEMP_DAY)` in place of `_band_targets`, unless you can show that the two-sided form is better at 19.5, at 20 and while away without a return. State its price in the note: the fault below 21 stays.
2. Failing tests to name: away without a return, a weekend day under 21, and 22 or more by day. Nobody at 21 or below gets another plan, to the last bit.
3. Correct the text on commit 4 (the cold day, spring, the worst case at a derate of 0.3) with the review's figures; name the second reader of `_stored_thermal_energy` in commit 3 and its test.
4. Two carries to take a stand on, each in two lines: what R13-SOLVE-RECORD gives up (refs/heads/probe/pre-t-fix-r13-solve-record-d RESULT.md, "Not met"), and whether any of it belongs in these commits.
- Keep the note at its length or shorter. Never production code.
- Result: RESULT.md (at most 25 lines) on refs/heads/probe/pre-t-design-r13-seam-objective-2, first line INCOMPLETE until `Design ready: <40-hex>`; every note ends with a Carry to a live group or `dismissed: <reason>`. Write each blocking point there the moment it stands.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. Push work in progress at every finished step. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-seam-objective`