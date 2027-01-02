Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-zone-thermometers-final

Model: opus because it judges what each zone of a house is heated to.
Decision: whether the thermometer repair (#5804) can merge for v12.2.

Role: fix reviewer (dev/governance/roles/fix-review.md at origin/main). Head 86c74f6cb84497615ad2489d2aa90ad60db02a8c on refs/heads/handoff-wip/r13-zone-thermometers, base 4c865d50d1. The builder's account: RESULT.md, BODY.md on refs/heads/probe/pre-t-fix-r13-zone-thermometers.
- With a harness of your own, both ends: a zone made in the setup form reads its own thermometer; an update from v12.0.0 with stored zones; a zone without one; a thermometer that goes silent.
- The builder measured a sunny two-zone house 0.09 to 0.15 K cooler on average, more hours of zone two below 20 C and 23 to 26 starts, and says a hand-written sensor in the unchanged base gives the same. Check that claim: if it holds, it is accepted; say so with your figures.
- Null control: a house whose zones have no thermometer plans the same to the byte. The valve house that does not repeat itself on the base: compare its plan inputs.
- The set-up matrix: one zone, two zones, rooms, valve, two tanks, combi tank, cooling.
- Not run by the builder: entities.py, doc_claims.py, harness_headers.py, features_model.py, stress.py whole. Run them at the exact head, each with exit code 0 and its count line, before the word merge. So too features.py and structure.py.
- Result: RESULT.md (at most 25 lines) on refs/heads/probe/pre-t-review-r13-zone-thermometers-final, first line INCOMPLETE until `Fix review: merge <40-hex>` or `Fix review: request-changes <40-hex>`; every note ends with a Carry to a live group or `dismissed: <reason>`. Write each blocking point there the moment it stands.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to the branch under review, plan/r13 or the roster, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-zone-thermometers`