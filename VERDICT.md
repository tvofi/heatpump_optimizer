Fix review: merge e4a72505ae7086188ebde4dfbc34f80ed934210c

bus-nonce: 43f76c36a475b9391f8f22eacf4cbe6c

Review round 2. Round 1 blocked 381bed1abd. Both of its block items are resolved at this head: the bus.sh sentinel token and the three upper-case readers. Both of its findings are also resolved: the replan `ABSORBED_RE` arm and the sentinel premise arm.

Note: figure: the body says `gate` is not in the `owed-reds` set. `merge_train.py owed-reds` lists `gate` at this review (ev/owed-reds.txt). The red `gate` showed at 65d1d1d3df is the umbrella of `tests / fast (3.14, 1/4)`, which the body answers, and pr-contract is green at the head. Carry: dismissed: paperwork; the underlying red is answered in the body
Note: figure: the roster figures have moved with the roster (now 493bc8b0a9). The six readers read 197 of 197 round-11 ids at the head and 140 of 197 at the base; the body says 194 and 138. `GROUP_NAME` matches 941 of 941 dashed roster ids, with 0 lost from the old shape; the body says 938. The direction is unchanged. Carry: dismissed: roster growth, re-derived above

## Findings

- Residual: in the two prose readers that take the first group-shaped token or a set of them (`review_strength.GROUP_RE.search` and `plan_page._GROUP_ID.findall`), the widened shape now reads a lower-case part suffix as part of the id. Examples are `R11-CARRY-FIXER-CONTRACT-p2` and `R10-CI-LAYOUT-P2b-pre2`. The old shape stopped at the roster group in these cases. Over the 2079 rows of `dev/programme/delivery/*.md`, old against new `GROUP_RE`: 1862 rows are the same and 89 now read a roster group they missed before. 3 rows read a roster group under the old shape and now read a non-group: 2665, 2673 and 4020 (ev/delivery-rows-old-vs-new.txt). `review_strength` then falls back to the branch. `_DELIVERY_TITLE` is not worse, because the old shape returned None for these titles too. Net, the change improves these readers. The sound reader is the longest roster-member prefix of each match. The control: rows 2665, 2673 and 4020 read their roster group, and the 89 gained rows stay gained. Carry: R11-CARRY-PREDICT-P2
- Surviving mutant: `tools/audit/seat/bare_array.py` `case_sites` `insub = [e for e in stack if e in ("sub", "bt")][-1:] == ["sub"]` replaced by `insub = "sub" in stack` survives `python3 -I tools/audit/seat/bare_array.py --self-test` (`bare_array self-test: ok`, ev/mutants-bare_array.txt). The mutant judges a here-document in backquotes nested inside a `$( )`, and bash 3.2's backquote scan does not count parentheses, so the mutant is not equivalent. No arm plants that nesting; the existing arm puts backquotes only at top level. The killing arm is a body holding `a ) b`, in a here-document opened inside backquotes that are themselves inside a `$( )`, with the expected result `[]`. Carry: R11-CARRY-PREDICT-P2
- Residual: carry 9's settle window (default 3600 s) is narrower than a gap measured on the commit the body cites. On fc11b95d8a, `cancel-superseded` started 2026-12-03T03:55:02Z. Every earlier-started run had completed by 02:37:45Z, a gap of 4637 s. A `prelude` and a `budget-raise-gate` run followed it (ev/fc11-checkruns.tsv). So a late run beyond the window can still land after a read was kept, and it is named only when the 3600 s TTL lapses. The original defect is bounded the same way, so the fix narrows it without closing it. The body's figures cannot be re-derived under its stated rule ("a row whose start is later than every earlier row's completion"): it states 6 such rows with a widest gap of 2225 s, and I count 39 rows (15 not skipped) with a widest gap of 4637 s. Control: rerun the walk over the check runs of the branch commits and of main's first parents, and set the window above the widest gap, or say why a gap over the TTL is out of class. Carry: R11-CARRY-PREDICT-P2
- Follow-up: the bus.sh premise arm tests the literal `R10-LIVE_x` and does not read the fixture's token from the `printf` beside it. An edit to the fixture token alone leaves the premise arm green and testing a stale literal. Control: change only the `printf` token to `R10-LIVEx` and the premise arm still passes, while the sentinel arm fails (ev/mutant-bus-sentinel.txt). Carry: R11-CARRY-PREDICT-P2

## Evidence

- Head reviewed: e4a72505ae7086188ebde4dfbc34f80ed934210c (ev/HEAD.txt). It is the PR's live head, and the body's `## Head` names it as merging 6fa186017e. The merge base is 7d58b5ba9f. `git merge-tree --write-tree origin/main HEAD` with origin/main at f213fba0a2 exits 0, so there is no conflict. `git diff <mb>...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- CI: `python3 tools/audit/seat/merge_train.py classify e4a72505ae7086188ebde4dfbc34f80ed934210c --pr 4062` prints `GREEN e4a72505ae7086188ebde4dfbc34f80ed934210c pending: none red: none`, rc 0 (ev/classify.txt). `tests / nightly-status` is red and is not in the owed-reds set (ev/owed-reds.txt). `governance / instrument-self-tests` is green at the head.
- `VERSION`, `custom_components/`, `RELEASE_NOTES.md`, `tests/golden/` and the manifest are untouched in the three-dot diff. No claim file moves.
- Carry 7, reader mutants, each the old upper-case shape restored with that file's self-test run (ev/mutants-readers.txt):
  - `carry_audit.GROUP_TOK` old shape: 2 failed.
  - O-brief exclusion dropped: 1 failed.
  - `plan_page._GROUP_ID`: killed (`got: R11-SEAM`).
  - `plan_page._DELIVERY_TITLE`: killed (`got: None`).
  - `review_strength.GROUP_RE`: 143 checks, 1 failed.
  - `size_durations.MARKER`: 1 failed.
  - `replan.ABSORBED_RE`: `self-test: 2 failed` (ev/mutant-replan.txt).
  
  Unmutated at the head: carry_audit 454/0, plan_page 158/0, review_strength 143/0 (under `-I`), size_durations 0 failed (ev/selftests-head.txt).
- Round-1 block repair: `bash tools/audit/seat/bus.sh --self-test` at the head reads `251 checks, 0 failed` (ev/bus-selftest-head.txt). With the fixture token put back to `R10-LIVEx`, it reads `251 checks, 1 failed`, `FAIL a body ending in a literal x is read whole, not cut by the sentinel strip (CARRY-LANDED-SENTINEL)` (ev/mutant-bus-sentinel.txt).
- Bash 3.2 rule (`bare_array.py`): `--check` at the head exits 0 with nothing printed. `--check --ref 65d1d1d3df` prints `tools/pr/prepr.sh:131: PIN_AWK=$(cat <<'AWK'` and exits 1. At origin/main it exits 0. Hand mutants (ev/mutants-bare_array.txt):
  - `neutral32` always True: killed.
  - `doc_sites` dropped from `scan`: killed.
  - the escape step passing one character: killed.
  - quote nesting off: killed.
  - the backquote exclusion in `insub`: survives (Findings).
  
  Not verified on a real bash 3.2, as in the body: none is available here.
- Carry 8: the only `git show <ref>:<path> >` blob write in `.github/workflows/*.yml` is `tests.yml:1380`. The neighbouring `git cat-file`/`git archive` forms write no file. The `mutation-pins` job has no job-level `PINNED` for the step-level rename to shadow, and the value `github.event.pull_request.base.sha` is unchanged, which matches the other restore sites (tests.yml 1617, 2572, 2843).
- Carries 8 and 9, prepr self-test at the head and under each mutant (the census `git show` line deleted; the settle predicate replaced by `true`): 
  - Head: `589 passed, 0 failed` (ev/prepr-selftest-head.txt).
  - Census line deleted: `576 passed, 13 failed`, the same 13 arms the body names (ev/prepr-selftest-m8.txt).
  - Settle predicate replaced by `true`: `585 passed, 4 failed`, the same 4 arms the body names (ev/prepr-selftest-m9.txt).
  
  Each matches the body's round-2 figures.
- Figures re-derived: `friction_keys.mjs` at the head prints `accepted_entries=174`, `no_file=105` and `no_file_ids=84`, matching the body (ev/friction_keys-head.txt). The roster figures are in the Note above (ev/readers-194.txt, ev/group-name-938.txt). The reader enumeration rule from the body, run at the head, returns the same lines and dispositions as the body lists. No finder's harness is named, so step 2 is not applicable.
- Carry 10 is routed to R11-CARRY-PREDICT-P2 pending an owner ruling. Carry 6 is dismissed with its measured 520-of-520 bound. Carry 3 is moved. Carries 0, 1, 2, 4 and 5 are on main via 5e11c48f39. I did not re-open these dispositions beyond carry_audit's `3 routed, 0 unrouted, 0 bad`.
