Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-brc-join-engine

Model: opus because this is the last fix-review verdict on the largest change of the round.
Decision: whether the big batch may merge at its joined head.

You are an independent fix reviewer (dev/governance/roles/fix-review.md at main); you wrote none of it. tvofi/heatpump_optimizer, full history. Joined head: a924c3d201867e011103d85e1d71e06a612e1f5f on refs/heads/handoff-wip/r12-brc-on-m2-final. It holds the batch frozen at 948da55b12, the late repairs 91c379088d (reviewed apart: pull request 5031, f72a15060f and probe/pre-t-review-m2-live-read), and repairs made after the reviews.
Read ONLY what no reviewer has read: `git diff 948da55b12 a924c3d201867e011103d85e1d71e06a612e1f5f` without what comes unchanged from the late repairs and from main. Your part is the production code. The engine at 948da55b12 was reviewed in 6f79c7c950 (probe/pre-t-review-brc4-engine-948da55b): one block, dhw_charges.hold_to_the_hour; judge its cure (9fd6e21e80 and its pins) by that report's own houses, 111 and 174 among them, with its harness; the settled-bend commit eba4b396f8; the join itself, where the late repairs and the batch touch the same functions (pump_arbiter, coordinator, thermal_learning, valve_store, store_schema): each side's meaning must still stand in the merged text, shown with one test from each side.
Rules: the finders' harnesses, not the writers'. A block needs a case that a house would notice, or a check that cannot fail. Notes carry a destination (Carry: #issue, group or dismissed: reason). A verdict covers the whole head: say which parts by whom. Checks still running on other boxes (probe/pre-t-brc-fin-a to -d) are not yours to repeat; read them at the end. The head may get small commits (mutation ledger, claims, checks of brc-surv-a, -b, -c); I name the final head in your inbox and you read that difference before the final line. Give your findings as soon as you have them, do not wait for the final head.
RESULT.md on refs/heads/probe/pre-t-review-brc-join-engine, checkpoint every 20 minutes, first line INCOMPLETE until done, then exactly `Fix review: merge <final head, 40 hex>` or `Fix review: changes needed <head, 40 hex>`. The text goes on a public pull request: no host names, no machine folders, code and product only.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-brc-join-engine`