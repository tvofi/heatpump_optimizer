Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# build-r13-docs-change-first

Model: opus because it writes the contract every fix reviewer follows and the refusal that holds it.
Decision: a head a policy reviewer can answer with `merge`, for tvofi's order of 2027-01-01: "Yes, build the simpler form".

You are the fixer of R13-DOCS-CHANGE-FIRST (dev/governance/roles/fixer.md at main). tvofi/heatpump_optimizer, full history, from origin/main.
The study behind it: refs/heads/probe/pre-t-judge-r13-doc-map, RESULT.md (section 6 is the group's text), readers/dout*.json and BRIEF*.md (what the three change-first readers were asked; keep the step's words close to what was tested), diffread_key.json.

Build:
1. dev/governance/roles/fix-review.md, one step for a change that alters the meaning of product or tool code. The reviewer first lists, from the diff alone, the facts a reader could notice: screens, menus, order, lists, counts, defaults, names, what is written when. Then searches README.md, docs/, the strings and translations source, services.yaml, blueprints/ and the tool's own page for them, and names every sentence the change makes false. In text a user reads it blocks until the sentence is corrected in the same pull request; in developer text it is a `Note:` with its `Carry:`. The verdict carries one line, `Docs: <facts> | <words searched> | <sentences, or none>`. Say it once, here; fixer.md may get one clause that the fixer does the same reading before the handoff only if its cap has room and it duplicates nothing. Stay inside every cap of policy_lint.mjs --budgets: cut spent text in that contract to pay, raise nothing.
2. tools/audit/seat/bus.sh: `push-verdict` refuses a `merge` or `blocked` verdict without a well-formed `Docs:` line where the pull request changes the meaning of code under custom_components/ or tools/. A change of comments, layout or tests only, and a pure move, owes none. Decide "meaning" by one existing helper if the tree has one (look first: the study's tool/docmap.py, tests/, tools/ci/), not by a second rule of your own; where it cannot decide, it asks for the line. Facts without search words, or an empty field, is refused, and the refusal prints the shape. A delta review says the same about its delta.
3. tools/audit/seat/review_packet.py prints the heading and, if it is cheap, the changed strings, constants and labels as a start for the list. Its instruments page and bus.sh's page say the new line in a sentence each.
4. Verdicts already in flight: a verdict whose nonce was minted before this merges must still post. Show how.
5. Failing tests first: a product change without the line accepted today, refused after; the four changes that owe none; a malformed line; a nonce from before.
6. Forward-carry, in the body and not in the code: the blind replay once a round (21 merges of diffread_key.json; keep the step while readers find at least 7 of the 25 sentences, withdraw it below that). Destination: the round-end step of dev/audit/README.md if one sentence fits its cap, else `Carry: R13-DOCS-CHANGE-FIRST`.

Mind: branch refs/heads/handoff-wip/r13-gate-1b also works on the seat tools and has not merged. Run `git merge-tree --write-tree` of your head with it and keep your edits apart from its lines; name any conflict. No new required check, no new instrument file unless a test needs one (then classify it).
It is policy: the body says in plain words what changes for a reviewer, for tvofi to read. Ids and quotes only for what they decide; no opinion on anyone.
Long runs in the background, waits of at most five minutes; PROGRESS.log on your comms ref. Code on refs/heads/handoff-wip/r13-docs-change-first. RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-build-r13-docs-change-first, first line INCOMPLETE until prepr (scoped) and the self-tests of the touched tools are through, then `Fix done: <40-hex>`. No pull request, no comment.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `build-r13-docs-change-first`