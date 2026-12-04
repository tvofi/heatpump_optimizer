R11-CARRY-PREDICT, part 2: carries 6 to 10. Carries 7, 8 and 9 are built, each with self-test arms. Carry 6 is dismissed with its measurement. Carry 10 goes to a ruling, because the barrier it asks for decides what a `## Friction` line may name. Carry 3 moved to R11-CARRY-PREDICT-P2 and is not touched here. The carries this part does not build, each on main or moved:
- Carry 0: implemented on main by 5e11c48f39 (PR 4025).
- Carry 1: implemented on main by 5e11c48f39 (PR 4025).
- Carry 2: implemented on main by 5e11c48f39 (PR 4025).
- Carry 3: moved to R11-CARRY-PREDICT-P2, after R11-INSTR-prepr-once; `tools/pr/prepr.sh` is untouched for it.
- Carry 4: implemented on main by 5e11c48f39 (PR 4025).
- Carry 5: implemented on main by 5e11c48f39 (PR 4025).

- **Carry 7** (`tools/audit/seat/roster_lib.py`, `tools/audit/carry_audit.py`, `tools/plan/replan.py`, `tools/audit/seat/plan_page.py`, `tools/audit/seat/review_strength.py`, `tools/plan/size_durations.py`): `roster_lib.GROUP_NAME` is the single shape of a group id where prose names one. `carry_audit.GROUP_TOK`, `replan.ABSORBED_RE`, `plan_page._GROUP_ID`, `plan_page._DELIVERY_TITLE`, `review_strength.GROUP_RE` and `size_durations.MARKER` read it; an O-brief token is excluded from `GROUP_TOK`. Before this, `Carry: R11-SEAM-store-cells` routed nothing, a PR titled `R11-SEAM-store-cells: ...` answered for `R11-SEAM` or for nothing on the plan page, and a delivery row or forward marker naming it read `R11-SEAM`.
- **Carry 8** (`tools/pr/prepr.sh` `PIN_AWK`, `.github/workflows/tests.yml` `mutation-pins`): the restore census now reads `git show <ref>:<path> >` as a restore, and only a classified `PINNED` source classifies it. The `mutation-pins` step's `PR_BASE` is renamed `PINNED`; its value is unchanged.
- **Carry 9** (`tools/pr/prepr.sh` `ancestry_reds`, `REDS_JQ`): a commit's read is kept only when its newest run completed `PREPR_ANCESTRY_SETTLE_S` (default 3600 s) before the read. The read now carries `C <completed_at>` per completed run, and a null completion time is never kept.
- **Repair of the round-1 block** (`tools/audit/seat/bus.sh` self-test): the CARRY-LANDED-SENTINEL fixture's token `R10-LIVEx` became a group id once `GROUP_TOK` read `GROUP_NAME`, so the arm was refused CARRY-MISSING. Its token is now `R10-LIVE_x` (`_` is outside `GROUP_NAME`'s segment class; the sentinel-less cut `R10-LIVE_` still reads `R10-LIVE`), and a new arm checks that premise against `roster_lib.GROUP_NAME` itself, so a later widening of the shape fails on the premise, not as an unexplained CARRY-MISSING.

## Head

d9cb06c8019fcbd33420693475ca958aa82c8326, merge base 7d58b5ba9fc2b6b0ccba617fe1ead762068fd944. Measured 2026-12-04T05:16Z; origin/main was then at d81251b243 (2026-12-04T04:50Z), which `git merge-tree --write-tree origin/main HEAD` merges without conflict.

## Mutation proof

Each mutant was applied to a copy of the head and the named self-test run; the tree was restored.

- Round-1 block, the fixture: the old token `R10-LIVEx` restored in both places: `bash tools/audit/seat/bus.sh --self-test` reads `251 checks, 2 failed` (`the sentinel fixture's token is no group id under roster_lib.GROUP_NAME, and its cut form is one (CARRY-LANDED-SENTINEL premise)` and `a body ending in a literal x is read whole, not cut by the sentinel strip (CARRY-LANDED-SENTINEL)`). At the head: `251 checks, 0 failed`. At 65d1d1d3df (the blocked head): `250 checks, 1 failed`.
- Round-1 block, the arm still does its job: the sentinel `&& echo x` removed from the body read (bus.sh `carry_landed`): `251 checks, 1 failed`, the CARRY-LANDED-SENTINEL arm.
- Readers, each reverted to its old upper-case shape (hand mutant, then `mutant_run.py --probe` where the line is 1:1):
  - `plan_page._GROUP_ID`: `plan_page self-test: 158 checks, 1 failed` (`a title naming a group with a lower-case segment answers for that group (got: R11-SEAM)`). `PROOF tools/audit/seat/plan_page.py:97 STMT_DEL: killed by tools/audit/seat/plan_page.py, which the diff changed; green on the head and on an inert edit`.
  - `plan_page._DELIVERY_TITLE`: `158 checks, 1 failed` (`a delivery title naming a lower-case-segment group is read whole (got: None)`). `PROOF tools/audit/seat/plan_page.py:98 STMT_DEL: killed by tools/audit/seat/plan_page.py, which the diff changed; green on the head and on an inert edit`.
  - `review_strength.GROUP_RE`: `review_strength self-test: 143 checks, 1 failed`. `PROOF tools/audit/seat/review_strength.py:140 LINE_REVERT: killed by tools/audit/seat/review_strength.py, which the diff changed; green on the head and on an inert edit`.
  - `size_durations.MARKER`: `size_durations self-test: 1 failed`. `PROOF tools/plan/size_durations.py:392 LINE_REVERT: killed by tools/plan/size_durations.py, which the diff changed; green on the head and on an inert edit`.
  - `replan.ABSORBED_RE` (the verdict's surviving mutant): before the new arm, `python3 -I tools/plan/replan.py --self-test` read `self-test: 0 failed` under it; with the arm, `self-test: 2 failed` (`absorbed: an absorber named with a lower-case segment is read whole (roster_lib.GROUP_NAME)`, and the harness's own unmutated-copy null control). `PROOF tools/plan/replan.py:218 LINE_REVERT: killed by tools/plan/replan.py, which the diff changed; green on the head and on an inert edit`.
  - `review_strength`'s added `sys.path.insert` deleted: `PROOF tools/audit/seat/review_strength.py:117 CALL_DEL: killed by tools/audit/seat/review_strength.py, which the diff changed; green on the head and on an inert edit` (under `python3 -I`, which prepends no script directory).
- Carry 9, re-run at this head: the keep predicate `[ -n "$cutoff" ] && [[ "$newest" < "$cutoff" ]]` replaced by `true`: `bash tools/pr/prepr.sh --self-test` reads 585 passed, 4 failed: `a commit whose runs completed inside the settle window is read again, never kept`, `so the run created after the others completed is named on the warm read`, `a completed run with no completion time is never kept (no time, no settle)`, `a run completed 120 s ago is inside the default window: read again`.
- Carry 8, re-run at this head: the census's `git show` line deleted: 576 passed, 13 failed: `this script and these workflows pass the verdict (null control)`, `a job writing the event base's blob into the checkout under another name than PINNED is unclassified`, `the same restore from a classified PINNED is the PR-only class, not a problem (null control)`, and the ten `governance.yml perturbed (...) passes (null control)` arms.
- Carry 7, `GROUP_TOK`: three mutants from `dev/audit/harnesses/r10_carry_parser_mutants.py`, applied one at a time: `P-group-upper` is killed by `a live group named with a lower-case segment is a destination`; `P-group-brief` by `and it lands nothing, as a brief needs no landing`; `P-group-end` by `grammar: a group token ends at the word`. The harness's own driver aborts on `PATTERN NOT FOUND ONCE I-blank-para` (Forward-carry).
- Diff mutants: `MUTANT_CMD="bash -c 'python3 tools/audit/seat/plan_page.py --self-test && python3 tools/audit/seat/review_strength.py --self-test && python3 -I tools/plan/size_durations.py --self-test && python3 -I tools/audit/carry_audit.py --self-test'"`, `python3 tools/audit/seat/mutant_run.py --diff 7d58b5ba9f...HEAD --cmd "$MUTANT_CMD" --max-mutants 40 --report-only`: 14 `SURVIVED` lines, each under `## Unpinned sites`.

## Unpinned sites

- `tools/plan/replan.py:218 LINE_REVERT`: survives only because `MUTANT_CMD` leaves out replan's self-test (156 s a run); killed by it, PROOF line above.
- `tools/audit/seat/review_strength.py:117 CALL_DEL`: survives only because `MUTANT_CMD` runs review_strength without `-I`; killed under `-I`, PROOF line above.
- `tools/audit/seat/review_strength.py:117 CONST_SWAP` (`sys.path.insert(1, ...)`): equivalent mutant; the seat directory is found at either position, as no other `roster_lib` is on the path.
- `tools/audit/carry_audit.py:1186`, `:1188`, `:1190`, `:1191`, `:1193 CALL_DEL`; `tools/audit/seat/plan_page.py:966`, `:969`, `:972`, `:975 STMT_DEL`; `tools/audit/seat/review_strength.py:481`, `:484 STMT_DEL`: each deletes one self-test `check(...)` call. A self-test cannot fail on the deletion of its own assertion; each check's kill of its production mutant is shown above, which is what the line pins.

## Null control

- `bash tools/pr/prepr.sh --self-test` at the merge base 7d58b5ba9f: 580 passed, 0 failed. At the head: 589 passed, 0 failed. (Round 1's 576 and 585 were at the earlier base 69c36b4448.)
- `bash tools/audit/seat/bus.sh --self-test` at the head: `251 checks, 0 failed`.
- `R11-CARRY-PREDICT` (upper-case only) reads whole under all six readers at the base and at the head (`[True, 'R11-CARRY-PREDICT', 'R11-CARRY-PREDICT', 'R11-CARRY-PREDICT', 'R11-CARRY-PREDICT', 'R11-CARRY-PREDICT']` both ends), and each reader's self-test carries that id as a null-control arm.
- Self-tests at the head: `plan_page self-test: 158 checks, 0 failed`; `review_strength self-test: 143 checks, 0 failed`; `size_durations self-test: 0 failed`; `carry_audit self-test: 454 checks, 0 failed`; `python3 -I tools/plan/replan.py --self-test`: `self-test: 0 failed`.
- Carry 9: `null control: past a 60 s window the same read is kept, so the 1 above is the window's`.
- Carry 8: a `git show` to stdout, writing no file, restores nothing. A `PINNED` from `inputs.head` stays unclassified.
- Carry 7: `CI-only` has no digit, so it stays prose and is unrouted, not a destination.

## Figures

- Group-id readers in `tools/`, enumerated by `git grep -nE 'R\\d|R\[0-9\]|\[A-Z0-9-\]\+|\[A-Z\]\[A-Z0-9-\]|\[A-Z\]\[A-Z0-9\]\*|\[A-Z\]\+\[0-9\]|GROUP_NAME' <rev> -- tools/`, less comment, `check(` and `expect` lines; the same rule at the base and the head. Every line it returns, with its disposition:
  - `roster_lib.py` `GROUP_NAME` and its four self-test lines: the owner of the shape.
  - `carry_audit.py` `GROUP_TOK`: reads `GROUP_NAME`, closed in this diff (round 1).
  - `replan.py` `ABSORBED_RE`: reads `GROUP_NAME` (round 1); its killing arm closed in this diff.
  - `plan_page.py` `_GROUP_ID`, `_DELIVERY_TITLE`: upper-case only at the base; read `GROUP_NAME`, closed in this diff.
  - `review_strength.py` `GROUP_RE`: upper-case only at the base; reads `GROUP_NAME`, closed in this diff.
  - `size_durations.py` `MARKER`: upper-case only at the base, and the verdict did not name it; reads `GROUP_NAME`, closed in this diff. At the base `Carry: R11-SEAM-store-cells` read `R11-SEAM`, a live group, so a forward was credited to the wrong group.
  - `bus.sh` line 2535: this diff's premise arm, reading `GROUP_NAME`.
  - `plan_page.py` `_ROUND_PREFIX` (`\AR\d+-`): a round prefix, not a group id; not a reader.
  - `r10_roster_sync_mutants.py:104`: a mutant's replacement text, the old shape by design; not a reader.
  - `brief_lint.mjs` `SCREAM_RE`: `SCREAMING_SNAKE` symbols, `_`-joined; not a group-id reader.
- Round-11 ids each reader reads whole, out of every `.groups[].group` of `origin/handoff/audit-r11-roster` (4453b6907e) `dev/programme/rosters/wave-r11-groups.json`, each wrapped in the reader's own context (`<id>: carries`, `| 1 | <id> | merged |`, `Carry: <id>`, `absorbed into <id>`). Base 7d58b5ba9f: 138 of 194 for each of `GROUP_TOK`, `_GROUP_ID`, `_DELIVERY_TITLE`, `GROUP_RE`, `MARKER`, `ABSORBED_RE`. Head: 194 of 194 for each. Command: `python3 readers.py <checkout>`, a scratch driver importing the six production symbols from that checkout (not landed: the self-test arms carry the cases).
- Dashed group ids of every roster `roster_lib.GROUP_NAME` matches: 938 of 938; ids the old upper-case shape matched and `GROUP_NAME` does not: 0. The rule is every `.groups[].group` of `dev/programme/rosters/wave-r*-groups.json`, `dev/archive/rosters/*.json` and the round-11 roster branch, unique, with a `-`. Command: `python3 -c "import re,json,glob,subprocess as s; n=set(); [n.update(g['group'] for g in json.load(open(f)).get('groups',[]) if isinstance(g,dict) and g.get('group')) for f in glob.glob('dev/programme/rosters/wave-r*-groups.json')+glob.glob('dev/archive/rosters/*.json')]; n.update(g['group'] for g in json.loads(s.run(['git','show','origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r11-groups.json'],capture_output=True,text=True).stdout)['groups']); import sys; sys.path.insert(0,'tools/audit/seat'); import roster_lib as r; d=[x for x in n if '-' in x]; old=r'[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+'; print(len(d), sum(bool(re.fullmatch(r.GROUP_NAME,x)) for x in d), sum(bool(re.fullmatch(old,x)) and not re.fullmatch(r.GROUP_NAME,x) for x in d))"` prints `938 938 0`.
- The sentinel token's domain: `seg_dests('Carry: R10-LIVE_x')` is `[]`, `seg_dests('Carry: R10-LIVE_')` is `['R10-LIVE']`, `seg_dests('Carry: R10-LIVEx')` is `['R10-LIVEx']` at the head.
- Carry 8, `PIN_AWK` problems over `.github/workflows/*.yml` (round 1, not re-taken: the census and workflows are unchanged since): base census on base workflows 0; head census on base workflows 1, `unclassified .github/workflows/tests.yml:mutation-pins`; head census on head workflows 0. Command: `pin_read problems .github/workflows/*.yml`, the function in `tools/pr/prepr.sh`.
- Carry 9 (round 1, not re-taken): check runs on fc11b95d8a (PR 4025) that started after every earlier-started run had completed: 6, one `tests / nightly-status` failure started 47 s after; over the 4 PR-4025 commits carrying runs plus 6 of main's first parents the widest such gap is 2225 s, below the 3600 s default window. Command: `gh api --paginate repos/tvofi/heatpump_optimizer/commits/fc11b95d8a/check-runs --jq '.check_runs[]|[.started_at,.completed_at,.conclusion,.name]|@tsv' | sort`, walking rows in start order and counting a row whose start is later than every earlier row's completion.
- Carry 6 (round 1, not re-taken): `ancestry_reds` reads one per commit of `merge-base..head`; the self-test arm `an all-green 520-commit branch reads each commit once: 520 calls` reproduces at the head. Check-run apps on fc11b95d8a: `github-actions` and `github-advanced-security`, by `gh api repos/tvofi/heatpump_optimizer/commits/fc11b95d8a/check-runs?per_page=100 --jq '[.check_runs[].app.slug]|unique'`; the second app's runs appear in no Actions runs listing.
- Carry 10 (round 1, not re-taken): `HPO_PLANDATA=$(mktemp -d) node dev/audit/rounds/round11/D13/s2/friction_keys.mjs` at the base and the head: `accepted_entries=174`, `no_file=105`, unchanged (harness sha1 c92ce534c7c811cb25cab9097d0a6e1ec654eddf).
- Gate scope: `python3 tests/closure.py select --diff 7d58b5ba9f` prints `MODE: FULL`, because `.github/workflows/tests.yml changes the gate itself`; CI's to run.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `git diff 7d58b5ba9f...HEAD --stat -- VERSION custom_components/ RELEASE_NOTES.md tests/golden/` prints nothing.

## Red checks

- `governance / instrument-self-tests`, step `Show the verdict bus refusing its own fixtures`, red at 381bed1abd (`bus self-test: 250 checks, 1 failed`, CARRY-LANDED-SENTINEL). At this head `bash tools/audit/seat/bus.sh --self-test` reads `251 checks, 0 failed`. It is not in the `merge_train.py owed-reds` set. Cheaper detector: that self-test, 86 s locally, existed already and was in no step of the round-1 seat's path because the change was to `carry_audit.py`, not `bus.sh`. The countermeasure is the premise arm above: the fixture now asserts, against `roster_lib.GROUP_NAME`, the shape fact it depends on, so a widening fails at the fixture's own premise. No wider countermeasure is built: the class (a fixture whose meaning depends on a shape another file owns) has this one measured instance.

## Forward-carry

- Carry 6 is dismissed. The cold bar needs a per-branch listing to stand in for per-commit reads, and the listing fails as a fail-closed source: it is keyed on a branch name, and `github-advanced-security` check runs appear in no Actions runs listing (Figures). Skipping a commit the listing omits would turn `ancestry_reds`'s UNCHECKED refusal into a skip, which the arm's fail-closed rule forbids. Repeat runs keep every commit whose runs are final and settled (carry 9). Carry: dismissed: the bound reproduces (one read per commit, 520 of 520 in the self-test) but its only candidate source cannot say a commit is empty; measured above.
- Carry 10 is pending the owner's ruling on the Friction vocabulary. One table can own it only if `checkPrBody` refuses an id `frictionKey` resolves to no file. At this base that would refuse 105 of 174 window entries; 84 of those name no tracked file at all, and they include every friction with a dispatch brief, which `policyKeyIndex` deliberately leaves verbatim (`BRIEF_FILE`). That rule changes what a seat may write in `## Friction` (the template's `<rule_id>`), so it is a contract change for the owner, not a fixer's choice. The control to carry: `friction_keys.mjs` reads `no_file=105` at the head, and the expected direction is 0 once the writer derives from the reader. Carry: R11-CARRY-PREDICT-P2
- `dev/audit/harnesses/r10_carry_parser_mutants.py` aborts at the merge base on `PATTERN NOT FOUND ONCE I-blank-para`. 7 of its 92 single-line mutants no longer occur in `tools/audit/carry_audit.py`: `I-blank-para`, `P308-carry`, `I-why-nb`, `D-maxsplit`, `D-after`, `D-rest-ws`, `D-rest-strip`. So the parser's mutation census runs nothing until they are re-cut. Control: each tuple's first string has `carry_audit.py` count 1. Carry: R11-CARRY-PREDICT-P2

## Friction

none
