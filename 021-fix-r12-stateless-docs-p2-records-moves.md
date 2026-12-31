Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-stateless-docs-p2-records-moves

Model: sonnet because the files, the moves and their readers are named, the gate checks them, and opus reviews the carry table.
Decision: whether a closed carry holds an item with no evidence and no owner, which keeps that file where it is.

tvofi/heatpump_optimizer. Post your comms INIT line first. `git fetch --unshallow --tags origin`. Base: origin/main once fix-r12-stateless-docs-p1-moves has merged, else the head of refs/heads/handoff/r12-stateless-moves; work on a branch of your own.
Pictures and logos stay; everything of Antigravity and Cursor stays. Records of past work are not dead: nothing here is deleted except where item 5 says so.

Do, and nothing beyond it:
1. Carry table, before any move. For `dev/programme/carries/carry-1645.json`, `carry-3529.json`, `carry-3885.json`, `carry-4239.json` and `.claude/workflows/carry-1921.json`: one row per carried item: carry | the item | evidence it is done (commit, test name or merged pull request, checked in the tree, not taken from a closed issue) | or its new owner (a group on the live roster, `handoff/audit-r12-roster`). carry-3885 words five items as open work. An item with neither goes in the pull-request body as unowned, and its file stays.
2. Move each file whose rows are all answered to `dev/archive/carries/`, and `.claude/workflows/wave-3l-groups.json` to `dev/archive/rosters/` (check its ten issues are closed; #457 was the blocked one). `git mv`, text byte for byte, listed in `dev/archive/README.md`. Fix every reader in the same commit: the comment in `tests/doc_claims.py` naming carry-1645, the closure tables' named entries (never a full `derive_closures.sh`), `tests/layout.json`, and what `tools/policy/policy_lint.mjs` and `.claude/workflows/web-fix-wave.js` name.
3. The three `docs/design/2026-09-05-*` folders (six files): first show for each design that it was built in full (the away-plan toggle especially); one that was not stays and is named in the body. Move the built ones under `dev/archive/`, with `tests/layout.json` and the line in `tests/entities.py` that reads them. The two November designs stay.
4. `tools/audit/archscore/ABOUT.md`: move the history passages to a file under `dev/archive/`. Keep the reach table (`tests/arch_score.py` compares it with the code) and every section that `calibrate.py`, `cases.py`, `shapes.py` or a test names. No sentence is rewritten; only the pointer lines needed.
   `dev/README.md`: the September plan is no longer "the plan of record"; say what it is now. The plan file stays where it is (scripts hold its path).
5. `.github/CODEOWNERS`: for each line naming a path that does not exist, find where those files went. If they moved and the new place has no owner line, add one; then remove the dead line. No existing file may lose its owner: list each path with its owner before and after in the body. This file is the owner's to approve.
6. Separate branch from main, records only: cut the spent sections of `dev/programme/RULINGS.md` (round-11 sections and the repeated lines) into `dev/archive/`, verbatim. Keep in place the six permanent rulings until they stand in policy (R12-CLASS-CLOSE-GOV), and every ruling still in force; in doubt it stays. Table: section | why spent.
Out of scope, do not touch: CLAUDE.md, dev/governance/, dev/programme/HANDOVER.md, dev/audit/README.md, every picture, .agents/, .cursor/.

Run tests/layout.py, the scoped gate and prepr scoped, as the preamble says. Push the code to refs/heads/handoff/r12-stateless-records and item 6 to refs/heads/handoff/r12-stateless-records-rulings, each with a pull-request body carrying its tables (tools/audit/seat/body_push.sh). No pull request. No home paths or account names. DONE with both head40, then end. Opus reviews the carry table row by row.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-stateless-docs-p2-records-moves`