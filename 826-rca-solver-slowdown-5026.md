Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# rca-solver-slowdown-5026

Model: opus because two solver checks pull against each other and the cause has to be found, not tuned
Decision: whether #5026's start change is repaired in round 12, or stays reverted and is built again in round 13.

tvofi/heatpump_optimizer, main at 5f85c2f1743fcf3e5db7ce83e10010721040c5d1. PR #5026 (merge 78d4d388f6d) made the solver do about twice the evaluations: tests/stress.py was green at 8d240c4ff5c and is red since (winter/tariff+cycle 316.9x against 207.3x, winter/tariff+cycle+pv 310.8x against 212.0x, winter/pv 146.0x against 138.5x).

The other team reports, unverified: keeping #5026's unified `_with_continuation` in optimizer.py cannot pass both tests/stress.py (at most 1.80x) and tests/optimality.py:397 (ftol) without a special case. A first repair (shared memo plus `_unique_starts`) switched on at 64 bounds or more, which is refused as a special case. They are now reverting only that start change, on handoff/r12-g1-5026-revert. That revert stays the way to a green main: do not wait for it, do not compete with it.

Your question: is their claim true, and if not, what is the simple general repair?
1. Where do the extra evaluations come from? Count them per start, per descent and per continuation step at 8d240c4ff5c and at main, on the red stress rows and on two rows that did not change. Which starts lead to the shipped plan, and which never do?
2. What did #5026 gain? Its plans against the old ones on tests/optimality.py's and tests/backtest.py's cases. Null: the same tree against itself, and prices moved by one millionth.
3. Test the claim. Candidates to try or refuse with a number: repeated starts, a start equal to a finished descent's end, a memo shared by all descents, stopping a descent that cannot beat the best, tolerance and scale set once for every size.
4. If a repair exists: a minimal patch on main, a failing test first, green on stress, optimality, features_plan and backtest with every budget unchanged, and no installation kind with a worse plan.
5. If none exists: the proof, and what round 13 should build instead.

No pull request, no comment, no push to any branch but your result ref. Setup: full history (`git fetch --unshallow --tags origin`), Python and modules as .github/workflows/tests.yml sets them, PYTHONPATH=tests/hastub. Measure alone on the box; count solver evaluations as well as seconds, since counts do not depend on the machine. Read dev/programme/RULINGS.md on optimizations first: simple, general, no special case, no size threshold, no budget raise, no check bent. Keep every run to what the question needs; run independent short ones side by side only when nothing is being timed. Publish after each step, INCOMPLETE until the end. Replace home and temporary paths by a placeholder. Post DONE with the ref and end.
Result ref: refs/heads/probe/pre-t-solver-slowdown-5026, an orphan commit: RESULT.md (first line `repair`, `no-repair` or `inconclusive`, then the cause in three sentences, the tables, the limits), patch.diff if there is one, and the harnesses.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `rca-solver-slowdown-5026`