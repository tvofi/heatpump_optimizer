Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# brc-pins2-5

Decision: which new code sites of the big batch no test guards; needed before its merge.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Fetch the refs named below. No pull request, no push to any branch but your own result ref. Publish a checkpoint after each part; the first line of RESULT.md is INCOMPLETE until you are done. The tree is a PREVIEW of the big batch (Batch R + Combi): ff5653914737eb098b188cf9931dfa50e7ae45cc on refs/heads/handoff-wip/r12-cloud-brc-ledger-hygiene, the four finished parts d49e6ad3a5, 42fc1106bf, ba0c4087f6 and 2508095016 joined on f24cf262ab. The frozen head comes later tonight and adds repairs of tests that stop part-way and the hot-water patch 905afe72cb; your result carries to it wherever the code is the same, so give file, function and commit with everything you state.

Check out ff5653914737eb098b188cf9931dfa50e7ae45cc. Find N as `git merge-base origin/main ff5653914737eb098b188cf9931dfa50e7ae45cc`. Run, in the background with its output in a file, so that a cut does not lose it:

    python3 tests/mutation_table.py --scope changed --base <N> --pin-killed --shard 5/6

You have shard 5 of 6; five other seats have the rest. Push a checkpoint at least every 20 minutes with what has ended so far. If the script refuses to start, publish its whole output and try nothing else; change no file by hand.
At the end RESULT.md holds: the command, its rc, its last 30 lines, the number of sites driven, killed, surviving and not run, and the full line of every survivor and of every site not run. Commit the files the tool wrote under tests/mutation_ledger/ on your ref too. No judgement on survivors: another seat reads them.

Your result ref is exactly refs/heads/probe/pre-t-brc-pins2-5 (RESULT.md at its root, plus the full log). An earlier run refused at start because of one stale ledger entry; that entry is gone in this tree. This run is shard 5/6.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `brc-pins2-5`