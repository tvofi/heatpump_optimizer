R11-CARRY-PREDICT, part 2: carries 6 to 10. Carries 7, 8 and 9 are built, each with self-test arms. Carry 6 is dismissed with its measurement. Carry 10 goes to a ruling, because the barrier it asks for decides what a `## Friction` line may name. Carry 3 moved to R11-CARRY-PREDICT-P2 and is not touched here. The carries this part does not build, each on main or moved:
- Carry 0: implemented on main by 5e11c48f39 (PR 4025).
- Carry 1: implemented on main by 5e11c48f39 (PR 4025).
- Carry 2: implemented on main by 5e11c48f39 (PR 4025).
- Carry 3: moved to R11-CARRY-PREDICT-P2, after R11-INSTR-prepr-once; `tools/pr/prepr.sh` is untouched for it.
- Carry 4: implemented on main by 5e11c48f39 (PR 4025).
- Carry 5: implemented on main by 5e11c48f39 (PR 4025).

- **Carry 7** (`tools/audit/seat/roster_lib.py`, `tools/audit/carry_audit.py`, `tools/plan/replan.py`): `roster_lib.GROUP_NAME` is now the single shape of a group id where prose names one. `carry_audit.GROUP_TOK` and `replan.ABSORBED_RE` read it, and an O-brief token is excluded from it. Before this, `Carry: R11-SEAM-store-cells` routed nothing.
- **Carry 8** (`tools/pr/prepr.sh` `PIN_AWK`, `.github/workflows/tests.yml` `mutation-pins`): the restore census now reads `git show <ref>:<path> >` as a restore, and only a classified `PINNED` source classifies it. The `mutation-pins` step's `PR_BASE` is renamed `PINNED`; its value is unchanged.
- **Carry 9** (`tools/pr/prepr.sh` `ancestry_reds`, `REDS_JQ`): a commit's read is kept only when its newest run completed `PREPR_ANCESTRY_SETTLE_S` (default 3600 s) before the read. The read now carries `C <completed_at>` per completed run, and a null completion time is never kept.

## Head

31c447c616644aba91513ebf512e9488b21b2102, merge base 69c36b44489d7f647ab64725fc361f0b33a6f4a2 (origin/main's tip at 2026-12-03T15:45Z).

## Mutation proof

Each mutant was applied to a detached worktree at the head, `bash tools/pr/prepr.sh --self-test` (or `python3 -I tools/audit/carry_audit.py --self-test`) was run, and the tree was restored.

- Carry 9: the keep predicate `[[ "$newest" < "$cutoff" ]]` replaced by `true`: 581 passed, 4 failed. The failing arms: `a commit whose runs completed inside the settle window is read again, never kept`, `so the run created after the others completed is named on the warm read`, `a completed run with no completion time is never kept (no time, no settle)`, `a run completed 120 s ago is inside the default window: read again`.
- Carry 8: the census's `git show` line deleted: 572 passed, 13 failed. Among the failures: `this script and these workflows pass the verdict (null control)` (the real `mutation-pins` job becomes unclassified), `a job writing the event base's blob into the checkout under another name than PINNED is unclassified`, `the same restore from a classified PINNED is the PR-only class, not a problem (null control)`, and the ten `governance.yml perturbed (...) passes (null control)` arms.
- Carry 7: three mutants from `dev/audit/harnesses/r10_carry_parser_mutants.py`, applied one at a time:
  - `P-group-upper` (the old upper-case shape) is killed by `a live group named with a lower-case segment is a destination` and `an invented lower-case group is read as one and refused as a bad destination`.
  - `P-group-brief` (O-brief exclusion dropped) is killed by `and it lands nothing, as a brief needs no landing`.
  - `P-group-end` (`\Z` dropped) is killed by `grammar: a group token ends at the word`.
  - The harness's own driver aborts at the merge base and at the head on `PATTERN NOT FOUND ONCE I-blank-para`, so these three were applied by a scratch driver that reads the harness's own tuples (see Forward-carry).

## Null control

- `bash tools/pr/prepr.sh --self-test` at the merge base: 576 passed, 0 failed. At the head: 585 passed, 0 failed.
- `python3 -I tools/audit/carry_audit.py --self-test` at the head: 454 checks, 0 failed.
- Carry 9: `null control: past a 60 s window the same read is kept, so the 1 above is the window's`.
- Carry 8: a `git show` to stdout, writing no file, restores nothing. A `PINNED` from `inputs.head` stays unclassified.
- Carry 7: `CI-only` has no digit, so it stays prose and is unrouted, not a destination.

## Figures

- Carry 7, round-11 group names `GROUP_TOK` reads, out of all of them. Base: 136 of 192. Head: 192 of 192. Command: `git show origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r11-groups.json | python3 -c "import sys,json; sys.path.insert(0,'tools/audit'); import carry_audit as c; g=[x['group'] for x in json.load(sys.stdin)['groups']]; print(len(g), sum(bool(c.GROUP_TOK.match(n)) for n in g))"`. Of the 56 rejected at base, 4 more were added since the carry counted 44 (the carry's rule was "a lowercase letter"; this one is "not matched").
- Carry 7, `carry_audit.seg_dests("Carry: R11-SEAM-store-cells")`. Base: `[]`. Head: `['R11-SEAM-store-cells']`.
- Carry 7, dashed group ids of every roster `roster_lib.GROUP_NAME` matches: 936 of 936. Ids the old shape matched and the new one does not: 0. The rule is every `.groups[].group` of `dev/programme/rosters/wave-r*-groups.json`, `dev/archive/rosters/*.json` and the round-11 roster branch, unique. Command: `python3 -c "import re,json,glob,subprocess as s; n=set(); [n.update(g['group'] for g in json.load(open(f)).get('groups',[]) if isinstance(g,dict) and g.get('group')) for f in glob.glob('dev/programme/rosters/wave-r*-groups.json')+glob.glob('dev/archive/rosters/*.json')]; n.update(g['group'] for g in json.loads(s.run(['git','show','origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r11-groups.json'],capture_output=True,text=True).stdout)['groups']); import sys; sys.path.insert(0,'tools/audit/seat'); import roster_lib as r; d=[x for x in n if '-' in x]; print(len(d), sum(bool(re.fullmatch(r.GROUP_NAME,x)) for x in d))"`.
- Carry 8, `PIN_AWK` problems over `.github/workflows/*.yml`. Base census on base workflows: 0 (the defect: the `mutation-pins` restore is not seen). Head census on base workflows: 1, `unclassified .github/workflows/tests.yml:mutation-pins`. Head census on head workflows: 0. Command: `pin_read problems .github/workflows/*.yml`, the function in `tools/pr/prepr.sh`. Restore sites reading a restore source (`restore_source` or `steps.source.outputs.sha`) in `.github/workflows/`: 0, by `git grep -c "restore_source\|steps.source.outputs.sha" -- .github/workflows/` (no output). So "first parent like the other restore sites" has no site to match at this base. The census accepts the same classified sources it accepts for a checkout, and every other restore site in `tests.yml` reads `github.event.pull_request.base.sha` too.
- Carry 9, check runs on fc11b95d8a (PR 4025) that started after every earlier-started run had completed: 6. One is `tests / nightly-status`, conclusion `failure`, started 47 s after. Over the 4 PR-4025 commits carrying runs plus 6 of main's first parents, the widest such gap is 2225 s, below the 3600 s default window. Command: `gh api --paginate repos/tvofi/heatpump_optimizer/commits/fc11b95d8a/check-runs --jq '.check_runs[]|[.started_at,.completed_at,.conclusion,.name]|@tsv' | sort`. The rule: walk the rows in start order and count a row whose start is later than every earlier row's completion.
- Carry 6, `ancestry_reds` reads per commit on a cold run: one per commit of `merge-base..head`, by the loop's construction. The self-test arm `an all-green 520-commit branch reads each commit once: 520 calls` reproduces at the head. The listing a cold bound would need:
  - The branch's runs: 16 runs over 4 head SHAs, by `gh api "repos/tvofi/heatpump_optimizer/actions/runs?branch=fix/r11-carry-predict&per_page=100" --jq .total_count`. Those are exactly the 4 of its 8 commits whose check-runs read non-zero.
  - Check-run apps on fc11b95d8a: `github-actions` and `github-advanced-security`, by `gh api repos/tvofi/heatpump_optimizer/commits/fc11b95d8a/check-runs?per_page=100 --jq '[.check_runs[].app.slug]|unique'`. The second app's runs appear in no Actions runs listing.
  - Repository-wide runs since 2026-12-02: 889, by `gh api "repos/tvofi/heatpump_optimizer/actions/runs?created=%3E2026-12-02&per_page=1" --jq .total_count`. That is about 9 pages a day, not a bounded alternative.
- Carry 10, `HPO_PLANDATA=$(mktemp -d) node dev/audit/rounds/round11/D13/s2/friction_keys.mjs` at the merge base and at the head: `accepted_entries=174`, `no_file=105`, unchanged (the harness sha1 is c92ce534c7c811cb25cab9097d0a6e1ec654eddf). The production reader (`policy_lint.mjs --normalize-friction-keys` over the harness's `--list` ids) keys 105 of 174 to no policy file, the same count. Of those 105, 84 name no tracked file at all (`frugal-*`, `handoff-wip`, `brief`, `fixer`, `PROMPT.md`) and 21 name a tracked non-policy file (`prepr.sh`, `body_push.sh`, `tests/entities.py`).
- Gate scope: `python3 tests/closure.py select --diff 69c36b4448` prints `MODE: FULL`, because `.github/workflows/tests.yml changes the gate itself`. That is CI's to run.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

none

## Forward-carry

- Carry 6 is dismissed. The cold bar needs a per-branch listing to stand in for per-commit reads, and the listing fails as a fail-closed source: it is keyed on a branch name, and `github-advanced-security` check runs appear in no Actions runs listing (Figures). Skipping a commit the listing omits would turn `ancestry_reds`'s UNCHECKED refusal into a skip, which the arm's fail-closed rule forbids. Repeat runs keep every commit whose runs are final and settled (carry 9). Carry: dismissed: the bound reproduces (one read per commit, 520 of 520 in the self-test) but its only candidate source cannot say a commit is empty; measured above.
- Carry 10 is pending the owner's ruling on the Friction vocabulary. One table can own it only if `checkPrBody` refuses an id `frictionKey` resolves to no file. At this base that would refuse 105 of 174 window entries; 84 of those name no tracked file at all, and they include every friction with a dispatch brief, which `policyKeyIndex` deliberately leaves verbatim (`BRIEF_FILE`). That rule changes what a seat may write in `## Friction` (the template's `<rule_id>`), so it is a contract change for the owner, not a fixer's choice. The control to carry: `friction_keys.mjs` reads `no_file=105` at the head, and the expected direction is 0 once the writer derives from the reader. Carry: R11-CARRY-PREDICT-P2
- `dev/audit/harnesses/r10_carry_parser_mutants.py` aborts at the merge base on `PATTERN NOT FOUND ONCE I-blank-para`. 7 of its 92 single-line mutants no longer occur in `tools/audit/carry_audit.py`: `I-blank-para`, `P308-carry`, `I-why-nb`, `D-maxsplit`, `D-after`, `D-rest-ws`, `D-rest-strip`. So the parser's mutation census runs nothing until they are re-cut. Control: each tuple's first string has `carry_audit.py` count 1. Carry: R11-CARRY-PREDICT-P2

## Friction

none
