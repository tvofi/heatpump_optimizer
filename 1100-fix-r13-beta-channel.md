Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-beta-channel

Model: opus because the stamp is the one door to a release.
Decision: whether the first trial version can go out before v12.1.0.

You are the fixer (dev/governance/roles/fixer.md at main) of R13-BETA-CHANNEL in tvofi/heatpump_optimizer, a planned instrument group: its entry in dev/programme/rosters/wave-r13-groups.json on refs/heads/handoff/audit-r13-roster. Owner order: "Consider a beta channel with up to 10 releases within a round". Base: main.
Wanted: `tools/release/stamp.py` can cut a trial version vX.Y.Z-beta.N from a green main, marked as a pre-release on GitHub, so that only a home that has switched on trial versions in HACS is offered it. A trial version empties no claim file, does not count as the last release for the next real stamp, and its notes say what is new and how to go back. The eleventh in a round is refused. Real stamps behave exactly as before: show it by running both on copies. Check how HACS and Home Assistant read such a version and the manifest's version, from their sources. One short part for users in README.md.
Measure each of these with a failing test first. No release, no tag and no pull request is made by you.
Branch refs/heads/handoff-wip/r13-beta-channel. RESULT.md on refs/heads/probe/pre-t-fix-r13-beta-channel, first line INCOMPLETE until `Fix done: <40-hex>`; at most 40 lines. Push STATE.md at each finished step: another session may go on from you. Long runs in the background. Facts about code and tests only; no comment on GitHub.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-beta-channel`