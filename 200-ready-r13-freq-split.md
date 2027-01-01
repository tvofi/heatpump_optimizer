Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# ready-r13-freq-split

Model: sonnet because the repair is built and in review, and every step here has a check that says right or wrong.
Decision: whether D16-s2-01 (#5209) can go to GitHub as a pull request of its own on 2 January, in v12.0.1.

Repository tvofi/heatpump_optimizer. The repair: refs/heads/handoff-wip/r13-hotfix-freq-split at ba491cec00a9198dcaf08e053ddea48e93f0c973; its builder's record and release note: refs/heads/probe/pre-t-hotfix-r13-freq-split, RESULT.md. Its base is on main since #5792 (4989674191b5). Four other repairs go to GitHub in another pull request (refs/heads/handoff-wip/r13-repairs-joined): not yours.
You are its fixer for the handoff only (dev/governance/roles/fixer.md at main): change no production line.
1. On refs/heads/handoff-wip/r13-freq-split-ready: the repair merged with origin/main. In the background: tests/structure.py, `tests/closure.py no-copies`, tests/doc_claims.py, and the scoped gate `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh`. A red is compared with origin/main on the same box before it is called ours.
2. `tests/mutation_table.py --scope changed --base origin/main --pin-killed`, then `--max 0`; `tests/closure.py check`, recorded as dev/governance/rules/gate-scoping.md and ci-autofix.md say. A site no test kills is named.
3. BODY.md and TITLE.txt by .github/PULL_REQUEST_TEMPLATE.md (headings of checkPrBody in tools/policy/policy_lint.mjs): finding, rule, failing test, null control, only as far as the builder's record or your own run shows it; `Closes` for 5209 and nothing else (#5346 stays open); the changed behaviour for somebody who updates; every finding line with its `Carry:`. Roster group R13-FIX-FREQ-SPLIT on origin/handoff/audit-r13-roster. Then `node tools/policy/policy_lint.mjs --pr-body BODY.md`, `python3 -I tools/audit/carry_audit.py --roster-ref origin/handoff/audit-r13-roster check --body BODY.md`, `bash tools/pr/preflight.sh 5209 < BODY.md`.
4. Before you finish: fetch the repair's branch; if its head moved (the review may send it back), merge it and run again what it reaches.
RESULT.md, BODY.md, TITLE.txt, STATE.md on refs/heads/probe/pre-t-ready-r13-freq-split, first line INCOMPLETE until `Ready: <40-hex>`, at most 30 lines. No pull request, no comment on GitHub. Facts about code and tests only.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `ready-r13-freq-split`