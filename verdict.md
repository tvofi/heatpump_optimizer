Fix review: merge cd77caf83c4dde8183bccb5025b5b2274abd7064

bus-nonce: 8edb1115a12da14b19b15f619e6c6e28

## Round

First review of #4777 (round 1). Head re-read via REST: `pulls/4777` head.sha = cd77caf83c4dde8183bccb5025b5b2274abd7064.

## Evidence

- RESULT: role contract current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` prints 0 lines.
- RESULT: diff (three-dot against merge base d178aa90ce) = 6 files, record and classification only: four generated files under `dev/programme/round11/state/`, `dev/programme/delivery/4777.md`, two lines in `tests/layout.json`. No `custom_components/`, test, instrument or claim-file change; `VERSION`, manifest and `RELEASE_NOTES.md` untouched.
- RESULT: mutation proof n/a (no production line); the body's null control re-run instead, ev/layout_guard.txt: at head `layout: GUARD: 0 refusal(s) against d178aa90ce4a`; with both `tests/layout.json` lines reverted, `5 refusal(s)` (4 placement + 1 new-reference), matching the body's 5.
- RESULT: step 14, each half earns its own movement: removing only the `historical` entry `dev/programme/round11/` gives 1 refusal (the new-reference to retired `tools/audit/README.md`); removing only the placement glob `dev/programme/round11/**` gives 4 (placement). Both lines mirror the round-10 entries already on main; neither exempts anything outside `dev/programme/round11/`.
- RESULT: regenerated, not hand-edited: `state_docs.py --roster-ref 116f165aee --roster-path dev/programme/rosters/wave-r11-groups.json --pr-state <the six open PRs RESUME-CURRENT lists> --mirror` (dry run) reproduces PLAN-TABLE.md, RESUME-CURRENT.md and NEXT-SESSION-PROMPT.md with only the roster label differing (sha vs `origin/handoff/audit-r11-roster`); FLOW-BOARD.md differs in its window end and counts, which are a function of origin/main and the roster tip as they stand now (ev/state_docs_regen.diff). The live roster tip has since moved to 063a032bcd; the body already says to regenerate at the closeout run. Instrument: my own `--pr-state` fixture (builder's, this seat) because `resume_doc`'s online path needs GraphQL, which this cloud seat cannot reach.
- RESULT: bare-ref claim verified: `git grep fix/r11-carry-loop-ledger` at the head over the body's paths prints only `dev/programme/rosters/wave-r11-groups.json:4166`; `refs/heads/fix/r11-carry-loop-ledger` and `refs/tags/archive/fix/r11-carry-loop-ledger` both at 46b4e4d8df; roster 116f165aee's R11-CARRY-LOOP-LEDGER resume.branch = `archive/fix/r11-carry-loop-ledger`.
- RESULT: merges cleanly: `git merge-tree --write-tree origin/main cd77caf83c4dde8183bccb5025b5b2274abd7064` exit 0 (ev/merge_tree.txt).
- RESULT: CI: `merge_train.py classify cd77caf83c4dde8183bccb5025b5b2274abd7064 --pr 4777` prints `GREEN cd77caf83c4dde8183bccb5025b5b2274abd7064 pending: none red: none`, exit 0 (ev/classify.txt), re-run immediately before return.
- RESULT: owed reds: check-runs at this head (ev/check_runs.txt) carry `tests / coverage-ratchet` failure in run 50612263362 (in the owed set, ev/owed_reds.txt) and `pr-contract / pr-contract` failures in runs 50635636039 and 50612263362, both later green. The body's `## Red checks` answers both (coverage-ratchet: config_flow.py coverage originates on main, the diff touches no file the coverage run reads; pr-contract: cause in the body, detector `policy_lint.mjs --pr-body`). `tests / nightly-status` is red and outside the owed set: no answer owed. Trigger answered; the answer is not graded here.
- RESULT: step 6 class/axes: a one-seam record PR with no harness population; the body states one seam per item, so no enumeration rule is owed. No actuator path (step 16), no D12 axis reached.
- RESULT: forward-carry: body says none; no finding here constrains a later stage.

## Notes

- Note: stale-body: the `## Head` section repeats one paragraph three times and keeps superseded lines naming 603724a4eb as head and saying the #558 repair "moves it"; `## Red checks` opens "none known on GitHub at this head (no run yet)" above the reds it then lists. The head this verdict names is the one the first paragraph states. Carry: dismissed: paperwork in this PR's body, which the orchestrator's script rewrites at merge; no later stage depends on it.
- Note: owner-review: `tests/layout.json` is code-owned; the merge needs the owner's approving review, as the body says. Carry: dismissed: a merge precondition the ruleset enforces, not a finding.

## Findings

none
