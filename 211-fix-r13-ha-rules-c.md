Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-ha-rules-c

Model: sonnet because the live review spelled out each repair and its check.
Decision: whether R13-HA-RULES is ready for its final review.

Role: fixer (dev/governance/roles/fixer.md at origin/main). The seat before you ended without a result.
- Branch refs/heads/handoff-wip/r13-ha-rules, head ea9b43c2ed01e77d4cdd07fdfab441192b314982. Read RESULT.md and FOUND.tsv on refs/heads/probe/pre-t-review-r13-ha-rules and STATE.md on refs/heads/probe/pre-t-fix-r13-ha-rules. Anything unpushed from before is lost.
- Answer the findings: 1 (the two shims in frontend.py for a Home Assistant older than the oldest allowed one go, and the check names a shim of that kind anywhere), 3 (the two harnesses follow the renamed service function; the finder's harness for 5158 reads 0 again), 5 (the three ledger rows of removed lines go), the three unpinned sites (coordinator.py:4537, debugger.py:649, inputs.py:270), 4 (the totals line of quality_scale.yaml), and 2 as a Carry or a small repair: lovelace.mode is gone in Home Assistant 2026.12.
- Merge origin/main first (git's own merge; both sides' text where it conflicts), then refs/heads/handoff-wip/r13-removal-main 7ed87f5640390f9d614ff794074958311dc8bd8e, which merges before you. In that tree commit under the name `python3 -I tools/ci/seats.py name hpo-fixer` prints, mail 70032254+tvofi@users.noreply.github.com.
- Null control: an existing home notices nothing: no entity, unique id, service, option or stored key changes; commands and published states to the byte.
- Gate by dev/governance/rules/gate-scoping.md; entities.py and doc_claims.py whole at the last head; the real-Home-Assistant lane on the oldest and newest version; no budget raised.
- Result: RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-ha-rules-c, first line INCOMPLETE until `Fix done: <40-hex>`; at most 40 lines; what is not met, first. Every note ends with a Carry to a live group or `dismissed: <reason>`.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. Push work in progress at every finished step to the branch, with a STATE.md on the result ref. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply, never in a pushed file.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-ha-rules`