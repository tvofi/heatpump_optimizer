Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# brc-body

Model: sonnet because the facts are in the commits and reports, and tools/pr/prepr.sh grades the form.
Decision: the big batch's pull request opens tonight, so that GitHub's own tests run beside the reviews.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Head: a924c3d201867e011103d85e1d71e06a612e1f5f on refs/heads/handoff-wip/r12-brc-on-m2-final (small commits may follow); main dfbf802919. It holds the late repairs of pull request 5031 (91c379088d), which merge first: describe only the batch, and name 5031 as the first part. You write a text, no code, and open nothing.
Form: .github/PULL_REQUEST_TEMPLATE.md; pull request 5031's body is the model; shorter is better. Sources: `git log 91c379088d..a924c3d201867e011103d85e1d71e06a612e1f5f`, `git diff 91c379088d a924c3d201867e011103d85e1d71e06a612e1f5f`, and under refs/heads/probe/pre-t-: review-brc4-engine-948da55b (6f79c7c950), review-brc4-rest-948da55b (ebaa067aff, with out/unjudged.md), brc-on-m2-final, brc-tests-last, brc-seven-checks, brc-structure-pay, brc-hot-water-hold, brc-softplus, release-notes-v12-draft.
First paragraph: what a user gets, in plain words, with the four-day figures and what users must do (dhw_split, the combi notice, the month without a savings figure). Then by area. Needed sections beside the template's:
- `## Architecture score`: run tools/audit/archscore as tools/ci does for this head, give its dS line, and name every metric that rises with its reason.
- `## Raise justification` only if a *_budgets.json value goes up between dfbf802919 and the head: list each raise, the payments tried, and `Architecture score: dS`. Say in RESULT.md whether there is one; mandate 7995383668 on #3394 is the authority.
- `## Unpinned sites`: "none" when the last ledger commits are in; until then the list from the mutation check.
- `## Red checks`: to be filled at the final head; tests/stress.py's coverage floor is allowed by the owner for this merge (30 December) if speed is judged against main and 2ac50c3b08 together and every scenario neither judges is listed with evaluations and seconds (out/unjudged.md); the softplus verdict is retired, with its reason.
- the claims in tests/golden/claimed_drift.txt: how many, which direction, why.
Mutation proof and null control: three each, copied from the reports with their numbers. Known weaknesses stated openly, each with its Carry line: two-zone cold houses' hot water, longer solves on small stores behind a low outlet, unasked heat in mixed stores in mild weather. Group names only as in dev/programme/rosters/wave-r12-groups.json on refs/heads/handoff/audit-r12-roster.
Rules: no closing keyword beside an issue number; no statement about anybody but code and product; no home paths; no line saying who or what wrote it. If an id of a group has no published section: "Ids of these groups without a published section stay open carries on the roster", nothing more.
Check: node tools/policy/policy_lint.mjs --pr-body on the file and tools/audit/carry_audit.py, exact rc.
Your result ref is exactly refs/heads/probe/pre-t-brc-body: BODY.md, TITLE.txt (one line, no issue number) and RESULT.md (first line INCOMPLETE until done). 25 minutes.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `brc-body`