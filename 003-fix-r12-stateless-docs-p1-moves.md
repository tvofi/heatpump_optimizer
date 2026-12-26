Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-stateless-docs-p1-moves

Model: sonnet because the deletions, the fifteen moves and the three lines are named and the gate checks them.
Decision: whether a state document holds an open item with no owner, which stops that folder's move.

tvofi/heatpump_optimizer. Post your comms INIT line first. `git fetch --unshallow --tags origin`. Base: main's tip if #4924 is merged, else the head of #4924 (it changes tests/closure.py and tests/closures.json); work on a branch of your own.
tvofi, 25 December, verbatim: "You may delete the first 2. Pictures and logos stay, since they define the integrations visual design voice. I agree with moving round 9-11 to the archive" and "Yes, I still use antigravity". Everything of Antigravity and Cursor stays. Records of past work are not dead.

Do, and nothing beyond it:
1. Delete exactly `.claude/workflows/web-decomp-stage.js`, and `tools/audit/seat/codeql-triage-poll.sh` with `tools/audit/seat/instruments/codeql-triage-poll.sh.md`. With them: that page's line in `tools/audit/seat/INSTRUMENTS.md`, the INERT line in `tests/closure.py`, and whatever else a test refuses over the two names (`tests/closures.json`, `tests/case_closures.json`, `tools/ci/selftest_closures.json`: edit the named entries only; never run a full `derive_closures.sh`). The commit message names ab7f45c2ad as the last commit that holds them.
2. Move `dev/programme/round9`, `round10` and `round11` (15 files) under `dev/archive/` as `dev/archive/README.md` files such things, text byte for byte (`git mv`; show `git diff -M --stat` at 100% similarity), and list them in that README. Edit `tests/layout.json` for the old and new places; keep the `round*/phases.json` pattern, which the current round uses. Leave `tools/audit/seat/closeout.py` alone: it reads only the current round's folder.
   Before each folder moves: every item its documents show as not done that names an issue or pull request is closed or on the live roster (`handoff/audit-r12-roster`); any that is neither goes in your pull-request body, and that folder stays.
3. `ROADMAP.md` line 22: say what is planned without a round number. `tools/audit/seat/instruments/beatd.py.md` line 19: make the sentence true of the tree. `dev/archive/README.md`: the two files it names by their old paths.
Out of scope, do not touch: CLAUDE.md, dev/governance/, dev/programme/HANDOVER.md and RULINGS.md, dev/audit/README.md, dev/README.md, carries, rosters, docs/design/, every picture, .agents/, .cursor/.

Run tests/layout.py, the scoped gate and prepr scoped, as the preamble says. Push to refs/heads/handoff/r12-stateless-moves with the pull-request body (tools/audit/seat/body_push.sh); it goes into the next tools batch. No pull request. No home paths or account names. DONE with head40, then end.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-stateless-docs-p1-moves`