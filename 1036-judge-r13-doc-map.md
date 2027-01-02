Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# judge-r13-doc-map
Model: opus because it judges a mechanism every later change would pay for.
Decision: whether the owner's documentation map is built in round 13, and in which form.

The owner's idea, verbatim: "I have an idea how to stop documentation from becoming stale. Each user facing or developer documents gets all its parts tagged with unique identifiers that goes into one large matrix, that maps each part with the corresponding code file(s) or parts that it is associated with. Each time that code is changed, a mechanical check enforces a verification that everything in the affected document parts is still true or they get an update. Have an opus seat judge this idea, if truly helpful and with reasonable cost/benefit I want it built this round"

Judge it on measurements, neither for nor against it in advance. Base: origin/main. Production, docs and tools stay unchanged; prototypes live on your probe ref.

1. **What exists.** Read what already ties text to code: `tests/doc_claims.py`, `tools/audit/seat/text_ledger.py`, the closures in `tests/closures.json`, `brief_lint.mjs`, the D5 and D6 briefs, the text groups of rounds 11 and 12. What does each catch, and what stays open?
2. **The need.** From git history and the registers: how many stale or false statements in `README.md`, `docs/`, `dev/` and user-visible strings were found in rounds 10 to 12 and so far in 13 (`handoff-wip/finder-r13-D5-*`, `-D6-*`, only reported ones)? Take a sample of at least 40, drawn by a stated rule. For each: which change made it stale, was it stale from its first day, and how long did it stand?
3. **A prototype** that is enough to measure, for user documents and developer documents apart: parts by heading, paragraph or table row; map to file, to symbol, and to constant or setting name. Derive the map by machine where a part names its symbol, setting, entity or service, and count what only a person or model could map.
4. **Replay it** over at least the last 200 merges to main. For each grain: merges that fire, parts per firing merge (median, 90th percentile, largest), **recall** on step 2's sample, and **precision**: of a random sample of at least 50 firings, how many parts really needed a change? Null controls: a comment-only change, a pure move, a formatting change, a test-only change.
5. **The cost**, per merge and per round: a model's tokens and minutes per verification, CI seconds, size of the map and its conflicts between parallel branches, upkeep when parts are split or renamed, and the chance that "still true" is clicked without reading. How does the check show that somebody did verify? Compare `dev/governance/rules/defect-root-cause.md`'s cost test and the machinery cap in `ratchet-budgets.md` (a required check enters when one retires).
6. **At least three forms**, the owner's in full first; then for example identifiers derived from headings in place of hand tags, a map at symbol grain only for user documents, the check at the stamp or in the finder phase in place of each pull request, or facts generated from code so that they cannot go stale. Each with recall, precision and cost from the same replay.

`RESULT.md` on `refs/heads/probe/pre-t-judge-r13-doc-map`, first line INCOMPLETE until done, then one of `Judge: build as proposed`, `Judge: build this form: <name>`, `Judge: do not build`. Then in plain words for the owner, at most 250 words: what it would have caught, what it would cost, what you recommend and what it does not solve. Then the table of forms, the numbers with their commands, and, when it is built: a group text for the plan (scope, size, files, order after the text repairs or before them, the failing test that proves the check detects). Save and push after each step. No pull request, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `judge-r13-doc-map`