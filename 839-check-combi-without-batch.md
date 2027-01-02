Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# check-combi-without-batch

Model: opus because it judges whether one real kind of house may be shipped a version without its repair
Decision: whether v12.0.0 may ship without Batch R + Combi.

tvofi/heatpump_optimizer. Full history (`git fetch --unshallow --tags origin`). Read-only but for your result ref.
Ruling behind it (25 December): the known live installation with a layered combi tank must stay at least as good as it is today. Batch R + Combi (refs/heads/handoff/r12-batch-r-combi, 85255cf1) would improve such houses but is not ready, so v12.0.0 shall ship main plus the revert of #5026's search: head NOW = a5b4956115a9a399e00bf0a157b2f22779569653 (refs/heads/handoff/r12-g2-g1-joined).

Compare NOW with v11.2.0 (ab7f45c2ad) and v11.3.5 for the field house and four more combi houses: one and two zones, with and without a small directly fed group, a store maximum under 60 C. The field house and a physical store of 35 layers stand in refs/heads/design/r12-owner-combi-layered at dad7d929e6 (proto/r4/layered.py SETUPS['field'], live.py, plant.py); check that they still drive the present code, repair your copy where they do not, and say what you changed. Winter day at -10 C, mild day at 7 C, two price shapes. The plan of each version is walked in the SAME physical plant.
Report per house and day: cost with the end heat counted, K.h of the tap under 45 C, warmest and coldest room, warmest store against its entered maximum, energy, starts. Null: v11.3.5 against itself, and one house without a combi tank.
Answer: (1) is NOW worse than v11.3.5 or v11.2.0 anywhere, by how much, more than the null? (2) if so, which commit, and is there a small repair without the batch? (3) does the upgrade from v11.2.0 and v11.3.5 keep the house's settings and learned values?

Small parts side by side, no solver timing needed. PYTHONPATH=tests/hastub. No personal data of the installation in anything you publish: the set-up figures only. Publish to refs/heads/probe/pre-t-combi-without-batch an orphan commit with RESULT.md and harnesses: first line `ship`, `ship-with-repair` or `do-not-ship`, then the table, the answers, the limits; INCOMPLETE in the first lines until the end. Placeholders for home and temporary paths. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `check-combi-without-batch`