Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-l1-4bbe6752

Model: opus because it is the independent adversarial review of product code that switches legionella heating and boosts
Decision: whether batch L1 may merge into round 12.

tvofi/heatpump_optimizer, refs/heads/handoff/r12-l1-joined at 4bbe6752f735 (author seat 9759c17b and others of the other team; you wrote none of it). Base main 5f85c2f1743fcf3e5db7ce83e10010721040c5d1. Full history first (`git fetch --unshallow --tags origin`). A later head may add only tools/audit/seat/closeout.py; that part is reviewed already.

Follow dev/governance/roles/fix-review.md from main. Read the groups it serves on refs/heads/handoff/audit-r12-roster (dev/programme/rosters/wave-r12-groups.json): the direct-slab combi disinfection, actuation feedback part 2, the ledgered survivors, the docs and translation carries; compare each item with what the branch does.
1. Direct-slab combi disinfection: can the legionella run now start where it must not, never end, overheat a slab or a room, or be refused in a house where it worked before? Try a direct slab, a radiator house, both, and a combi tank without a direct slab as null; the winter and the summer case.
2. Boost expiry and actuation feedback: the exact boundary, a restart in the middle, a held Off, a feedback that arrives late or never.
3. Tests: does each new test fail without its fix (put the fix back out)? Any check loosened, any pin that changed only its expected value? tests/structure.py: is a budget raised, and why?
4. Texts and translations: each changed sentence against the code; all languages changed alike.
Repairs known elsewhere, not findings: the red checks from #5026 (features_plan, stress, doc_claims) and tests/features_model.py, whose script crashes on main (name _oy_ev, line 14588).

Run what you need in small parts, side by side where the box allows; do not run the full suite. No pull request, no comment, no push but your result ref. PYTHONPATH=tests/hastub for scripts outside tests/run.sh. A security or privacy fault: write only `private` and its file. Publish to refs/heads/probe/pre-t-review-l1-4bbe6752 an orphan commit with RESULT.md and your harnesses: first line `Fix review: merge <full head>` or `Fix review: changes needed <full head>`, then findings worst first with file:line and how to see each, then notes, then what you did not cover. Mark it INCOMPLETE in the first lines until the end. Replace home and temporary paths by a placeholder. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-l1-4bbe6752`