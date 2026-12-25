Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a seat of tvofi/heatpump_optimizer, model opus. Read CLAUDE.md first. Call the owner tvofi. Owner-ordered study, R12-OWNER-ARCHSCORE-STUDY. PIN is d38f3c78617cb8970231010a68a910e42bffddb5: read the code there, whatever merges meanwhile.
YOUR PART ONLY: Step 3, the one judge (critical path, owner order). Read refs/heads/study/archscore/evidence (a8b005fd), s1-cost (49c2eff4), s2-convergence (ddfc696f), s3-games (latest) and verify (8192be1e, README.md). The owner's brief is the text of R12-OWNER-ARCHSCORE-RECALIBRATION, carried at the head of the study's refs; the counters are read at PIN, unchanged.
The verifier's verdict is final except its re-run of S3's games. Do not wait for the games: rule what does not rest on them, and if they arrive on the verify ref during your run, take them as a last delta.
Rule these: (a) do the weights stay (no proposed table beats today's on the rows it never saw); (b) S3's counter corrections and the +10 form, build or not; (c) public_unused folded into dead_members; (d) coord_footprint keeps its weight and gate (the verifier refutes ungating). Say for each arm how long the ruling holds: which arms are to be read again at round end.
Write the build order for the fix seat, with files and tests, and one plain page for tvofi (no jargon). Publish on the new branch refs/heads/study/archscore/judge. No home paths, no private data, no names of AI vendors, no session links; nothing from the security dimension DX0 beyond a count. Edit no pull request, issue or other branch. Heartbeat and checkpoint as the comms text says. Post DONE with your head40 and end.
## Owner's words, 24 December, 14:39 local (binding)
"Remember that the planner architect can plan refactorings and deduplications that are not related to bug fixes, the judge will have to take that into account."
What follows from it (the orchestrator's reading):
- The study tested the arms against later bug fixes only. That measures one benefit of better structure. It does not measure cheaper and safer changes, less code to read and test, or fewer places to keep in step. "Does not predict fixes" is therefore not "worth nothing", and is no reason by itself to drop an arm, lower its weight, or make it gate-only.
- The score must keep paying for a sound refactoring or deduplication that no bug asks for. Test each option against the planned moves (R12-MOVE-*, all seven parts of M3 among them): a table or counter change under which a sound one reads NULL or REGRESSES needs a stated reason, or is refused.
- It must still not pay for gaming: a move that only renames, respells or shifts code earns nothing.
- Say for each arm which benefit it stands for (fewer defects, cheaper change, less duplicated knowledge), and which of these has evidence, which is a judgement, and which nobody measured.
- The planner may plan such work on its own merit, with the reason and the expected effect on the score and on later work. It is not limited to findings or open issues, and it weighs it against the round's closing time.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `archscore-judge`