Fix review: blocked 262a3d3e7b820dcf59fbd301b08d8be9b510f390 ci-red: classify RED, governance / instrument-self-tests introduced 2 (owner-only canary; self-tests outside tools/audit/seat/), reproduced at the merge base

bus-nonce: 3a1de05fb93f1d4965631b265d485150

Round: 1 (first review of #4213; full scope).

## Block

- `merge_train.py classify 262a3d3e7b --pr 4213` exits 1: `RED 262a3d3e7b820dcf59fbd301b08d8be9b510f390 pending: gate red: none introduced: 2`, `INTRODUCED Show a planted owner-only canary reaching no public path of the audit pipeline`, `INTRODUCED Show the self-tests outside tools/audit/seat/ refusing their own fixtures` (ev/classify-final.txt). Job 148800956164: `dev/audit/harnesses/owner_only_channel.py` prints `RESULT arms=48 failed=1` / `OWNER-ONLY CHANNEL BROKEN: SCOPES null: ...` and `tools/audit/check_scopes.py --self-test --repo .` prints `SELF-TEST FAILED` (ev/instrument-self-tests-job-148800956164.txt). A red head takes no merge verdict (C8; defect-root-cause.md: an instrument-self-tests step red at the head is a block).
- Reproduced at the merge base, not caused by the diff: locally `check_scopes.py --self-test --repo .` exits 1 with the same `FAIL D1` / `FAIL D2` lines and `SELF-TEST FAILED (accepted: owned twice False, unowned False; ...)` at both 44bcd60824 and 262a3d3e7b (ev/check-scopes-both-ends.txt, ev/cs-*.txt). The diff adds two prose files under `dev/programme/` only. Every other check of the review passes (below); once these steps are green at a head of this diff, nothing else here blocks.

## Evidence

- RESULT: diff at 262a3d3e7b against merge base 44bcd60824 adds exactly two files, `dev/programme/triage/r11-fold-in.md` (159 lines) and `dev/programme/delivery/4213.md` (1 line); no executable line, no `custom_components/`, `www/`, budget, closure, claim or golden file (ev/untouched.txt: 0 diff lines over VERSION, custom_components/, RELEASE_NOTES.md, tests/golden/).
- RESULT: null control re-run: the dispatch brief 08a4e0eace PROMPT.md's `r11-fold-in.md` block diffs IDENTICAL against the head's file (ev/null-control.txt).
- RESULT: `tests/closure.py select --files <the two paths>` prints `MODE: SCOPED -- 0 script(s) run, 40 scoped out.`, as the body states (ev/closure-select.txt); both paths sit under the `dev/programme/` INERT prefix.
- RESULT: `git merge-tree --write-tree origin/main 262a3d3e7b` exits 0, no conflict (ev/merge-tree.txt).
- RESULT: vacuous_probe at the head: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous-probe.txt). Mutation proof is n/a: no production or instrument line changed, so no mutant exists to kill; the D12 matrix is not reached (no `custom_components/` or `www/` path).
- RESULT: roles current: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty.
- RESULT: figure spot-check (ev/figure-spotcheck.txt): `machinery_ratchet.py --measure` at 44bcd60824 prints nonproduction_merges 450, target 454, merges_past_anchor 163, matching the record; `roster_edit.py` first-parent commits since 2026-11-15: 6, matching. The record's "158 merges, 17 to 23 a day" for 2026-12-03..09 is not re-derived: my UTC committer-date count of first-parent merges on 44bcd60824 gives 160, 8 to 38 a day, and the record names no time zone or date field.
- RESULT: steps 2, 3 (finder's harness, null control beyond the verbatim copy), 4 (claims: none moved), 5 (VERSION/manifest/notes untouched), 14 (no instrument number moved) checked; 16 not reached (no actuator path).
- CI at 262a3d3e7b: classify polled in the background, at least 60 s apart, until 01:18 UTC, WAIT until the final RED line above (ev/classify-polls.txt); `pr-contract / pr-contract` still in progress at the last read.
- `tests / nightly-status` red at the head is outside the `merge_train.py owed-reds` set, so it is owed no `## Red checks` answer and blocks nothing; the provisional `gate` failure at job 148802320385 printed `FAIL run(s) [48442901689] at this head are still being judged; their gate decides`, which is classify's WAIT, not a concluded red.

## Findings

- Note: figure-unverified: the record's merge count for 2026-12-03..09 ("158 merges, 17 to 23 a day") does not re-derive under a UTC committer-date reading (160; 8 to 38 a day), and the record names no enumerator definition; a paperwork note on a prose snapshot under `dev/programme/`, no stage scores against it. Carry: dismissed: a dated triage snapshot under dev/programme/, not a figure any later stage is judged against
- Follow-up: `tools/audit/check_scopes.py --self-test --repo .` fails at main 44bcd60824 itself (FAIL D1, FAIL D2: cells owned twice by s1 and s2 over custom_components/), so every PR whose CI runs this step on that base reads it as INTRODUCED; the repair is on main, not in this PR. Carry: dismissed: a main defect outside this PR, reproduced at the merge base in this verdict's evidence for the orchestrator who owns main's self-test lane
