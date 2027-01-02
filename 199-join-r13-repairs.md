Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# join-r13-repairs

Model: sonnet because the five repairs are built and reviewed elsewhere, and every step here has a check that says right or wrong.
Decision: whether the five small repairs can go to GitHub as one pull request on 2 January, in v12.0.1.

Repository tvofi/heatpump_optimizer. Branch refs/heads/handoff-wip/r13-repairs-joined at eb9d5d0e8c985c28fd060955df23a9b6a1d93184: origin/main 4989674191b5 with five merges, no conflict: handoff-wip/r13-hotfix-tibber-home (#5188), -store-save (#5143), -block-floor (#5108), -loop-reading (#5176), -freq-split (#5209). Each builder's record: refs/heads/probe/pre-t-hotfix-r13-<k>, RESULT.md (and BODY.md where there is one).
You are its fixer for the join only (dev/governance/roles/fixer.md at main): change no production line. A test that fails because two repairs meet is named in RESULT.md with its cause, and repaired only if the repair is in a test or a recording.

1. In the background, side by side where they do not disturb each other: tests/structure.py, `tests/closure.py no-copies`, tests/doc_claims.py, and the scoped gate `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh`. A red is compared with origin/main on the same box before it is called ours.
2. Mutation pins: the ledger holds old pins for lines the repairs changed (six refused at this head). Repair it with the tool: `tests/mutation_table.py --scope changed --base origin/main --pin-killed`, then `--max 0`. A site no test kills: write the test for it if the rule of the repair says what must hold, otherwise name it.
3. Closures: `tests/closure.py check`; record what the join needs as dev/governance/rules/gate-scoping.md and ci-autofix.md say.
4. Just before you finish, and at least once an hour: fetch the five branches; merge a head that moved (a review may send one back) and run again what it reaches.
5. BODY.md and TITLE.txt by .github/PULL_REQUEST_TEMPLATE.md (the headings checkPrBody in tools/policy/policy_lint.mjs requires): one part per repair with its finding, its rule, its failing test and its null control, taken from the builder's record and only as far as that record or your own run shows it; `Closes` lines for 5188, 5143, 5108, 5176 and 5209; where a check of an old behaviour was changed (block-floor, loop-reading) say so; the changed behaviour of each for somebody who updates; every finding line with its `Carry:`. Roster groups: R13-FIX-TIBBER-HOME, R13-FIX-STORE-SAVE, R13-FIX-BLOCK-FLOOR, R13-FIX-LOOP-READING, R13-FIX-FREQ-SPLIT, roster on origin/handoff/audit-r13-roster. Then `node tools/policy/policy_lint.mjs --pr-body BODY.md`, `python3 -I tools/audit/carry_audit.py --roster-ref origin/handoff/audit-r13-roster check --body BODY.md`, and `bash tools/pr/preflight.sh 5188 5143 5108 5176 5209 < BODY.md`.
6. NOTES.md: one line per repair for the release notes, in plain words for a house owner, under *Fixed* or *Changed behaviour*.

Push work to refs/heads/handoff-wip/r13-repairs-joined at each finished step. RESULT.md, BODY.md, TITLE.txt, NOTES.md and STATE.md on refs/heads/probe/pre-t-join-r13-repairs, first line INCOMPLETE until `Join done: <40-hex>`; at most 50 lines; what still waits for a moved head is said there. No pull request, no comment on GitHub. Facts about code and tests only.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `join-r13-repairs`