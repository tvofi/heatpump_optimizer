Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# m4-rehearse

Model: opus because records of a whole round are judged against what is really on the branches, and a release is rehearsed.
Decision: whether the records pull request can merge within minutes of the big batch, and v12.0.0 be tagged after it.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Nothing here is merged, tagged or pushed to main; no pull request.
Parts: main dfbf802919; the joined big batch with the late repairs, refs/heads/handoff-wip/r12-brc-on-m2-final (a924c3d201 now, small commits may follow); the records, refs/heads/handoff/r12-m4-joined 78159ae753; its report with TAG-LIST.md, retarget.sh, carries/ and set-bugs-confirmed.json on refs/heads/probe/pre-t-m4-one-branch (eb38a5bffe); the release notes draft refs/heads/probe/pre-t-release-notes-v12-draft (7067574e39).
1. Build a practice main: main, then a merge commit of the late repairs (91c379088d or newer on refs/heads/handoff-wip/r12-m2-three-reds, "PR 5031"), then one of the joined batch ("PR 5032" as a stand-in number), then the records on top. Resolve conflicts by joining both sides.
2. Go through TAG-LIST.md sections A and B on it, every step to the end, in copies: delivery rows, the objective record (objective_r12.py), roster edits on a copy of the roster, state documents with the pointers kept, all lints, entities.py, doc_claims.py, and the stamp's trial. Repair what breaks. Speed: run them side by side.
3. Read the records against the truth: HANDOVER.md, delivery rows, OBJECTIVE.json, root-cause records, rulings and the release notes must say what the practice main holds. The groups moved to round 13 are named as moved, not as done. Fill the notes' figure and text from 6f79c7c950 (probe/pre-t-review-brc4-engine-948da55b, the four-day table); the pump control reads the sensors at most a minute old; names of the two pull requests stay as marked places.
4. Write finish.sh: given the real numbers and merge commits of the two product merges, it does everything that is left, checks that no marked place is left in any file (the stamp does not see them), and prints what it did. Try it on the practice main; say how many minutes it takes.
5. Which checks of a records-only pull request run on GitHub, and which of them can be proven beforehand on this practice tree.
Ids of a group without a published section there stay an open carry: name them as unbuilt, nothing more. Public text: no host names, no machine folders, no opinions about people.
Your result refs are exactly refs/heads/handoff-wip/r12-m4-ready (the records, on top of the joined batch) and refs/heads/probe/pre-t-m4-rehearse (RESULT.md, first line INCOMPLETE until done; finish.sh; the filled release notes). Checkpoint every 30 minutes.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `m4-rehearse`