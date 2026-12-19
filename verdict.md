Fix review: merge feac594d306dbf0c94ae9e445fcbe66b5b8e996e

bus-nonce: 030aee05ef1e0591cce2a74accc3f437

## Summary

Round 1 of review for #4357 at head feac594d306dbf0c94ae9e445fcbe66b5b8e996e (live head re-read before return; unchanged). The diff adds six root-cause records under `dev/audit/rca/`, their evidence and probe scripts under `dev/audit/rca/r11-friction-families/`, six `_rca` register entries and two `rca` citations in `dev/audit/config/bugclasses.json`, and the delivery row `dev/programme/delivery/4357.md`. It touches nothing under `custom_components/`, `tests/`, `VERSION`, the manifest or `RELEASE_NOTES.md`.

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main feac594d` exit 0, tree 9b6d9a4aab (ev/merge-tree.txt). Merges cleanly.
- RESULT CI: `merge_train.py classify feac594d… --pr 4357` read `GREEN feac594d306dbf0c94ae9e445fcbe66b5b8e996e pending: none red: none` at 18:10:01 UTC (ev/classify.log). The check-runs API lists `tests / nightly-status` as failure. That check is outside `merge_train.py owed-reds` (`tests / mutation`, `tests / typing`, `validate / validate-hacs`), so it owes no answer and blocks nothing.
- RESULT review packet: `review_packet.py render` refused `head-ready` and `required-red`. Both refusals come from its `classify --pr` read failing (rc 2: the GraphQL head read returns HTTP 403 from this session). The live re-read shows the PR head at feac594d through the REST API, and `classify` at that head is GREEN (above). The check-runs listing has one `gate` run with conclusion success.
- RESULT role currency: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- RESULT step 1 (mutation proof of the repair commit 16dc9943): I reverted `red_timing.py` to 5610ca0c and `node tools/policy/agreement.mjs` read `unregistered=1` (the bus-nonce grammar written twice). I reverted `analyze.mjs` alone and it read `unregistered=1` (the `Fix review:` grammar). With both restored it reads `unregistered=0`, the same as origin/main. Both refused=7 lines come from running without `--py-json FILE`, and main reads the same 7. Equivalence check: `review_strength.NONCE_RE.pattern` with `^` removed equals the old literal, and once the anchor is gone the M flag has no effect. The wave grammar from `policy_lint.waveVerdictRe` is `^Fix review:` anchored with no flags, so the dropped `/^Fix review:/i` pretest selected a superset and changed no result (four probe strings checked).
- RESULT body figures I re-derived from the committed evidence: perpr-A.tsv has 565 rows and perpr-B.tsv 54. red-timing.txt has 114 items: 65 in-flight, 35 known-red, 14 no-failed-run, and 18 known-red whose first failing check is not `tests / mutation`. rework.txt has 147 re-verifications; 107 have move `main` only, and 29 of those are non-merge verdicts. These match the body's 65 of 114, 18, 147, 107 and 29.
- RESULT rework_delta.py rerun at this checkout: it differs from the committed rework.txt on three rows only (#3844 ×2, #4055), which read `unread` here. Their heads are on deleted branches, which this clone does not hold. All three rows are `bot+main`, not `main`-only, so 107 and 29 do not move (ev/rework-rerun.diff).
- RESULT `python3 tools/audit/fold_ledger.py check`: `0 violation(s)`, `196 rca entries`, as the body states. bugclasses.json parses. The only removed lines are two array tails that gained a comma when the `R11-FRICTION-UNTAUGHT` and `R11-FRICTION-RED-AT-REVIEW` citations were appended.
- RESULT INERT: every changed path (`dev/audit/rca/...`, `dev/audit/config/bugclasses.json`, `dev/programme/delivery/4357.md`) matches an INERT prefix in `tests/closure.py`. `tests / closures`, `closure-scope` and `gate` are green.
- RESULT step 4: the diff touches no golden fixture and neither claim file. `env_drift.py --all` did not complete locally because `homeassistant` cannot be imported in this worktree's environment, so I rely on CI's green `gate` and ran no figure of my own.
- RESULT step 5: VERSION, manifest and RELEASE_NOTES.md are untouched (empty diff).
- RESULT step 10 (forward-carry): all six proposals named in the body are on origin/main. Five are in `dev/programme/triage/r11-roundend.md` from #4344 (3e96b7a4, an ancestor of origin/main). P-R11-DISPATCH-UNIT-REDS is ruled at line 876 of the same file. The dismissed carries resolve.
- RESULT step 11: the body's `## Red checks` names wave-script, instrument-self-tests, pr-contract and gate, which were red at 5610ca0c. None is in the owed set, and all are green at this head.
- RESULT the `ci-autofix.md` line 79 citation for P-R11-FRICTION-PIN-KILLED-CLAUSE resolves (`--pin-killed` clause at line 79).
- RESULT steps 2, 3, 6, 9, 14–16: not applicable. There is no production, test or gated instrument code, no finder harness, no actuator path and no budget, closure or score movement. The null controls are the records' own analyses, and their counts re-derive as above.

## Findings

none
